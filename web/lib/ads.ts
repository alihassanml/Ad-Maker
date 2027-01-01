import { createHash, randomBytes } from 'node:crypto';
import { existsSync } from 'node:fs';
import { mkdir, readdir, readFile, rename, rm, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { addRun, chatTurns, forget, lastRun, queue, workerOn } from './queue';
import type { Ad, HistoryItem, Project, Thread } from './types';

// Every ad has its own folder in ads\. The website writes ad.json once; after that only the worker changes it.
export const ADS_DIR = process.env.ADS_DIR ?? path.resolve(process.cwd(), '..', 'ads');
const ID = /^\d{8}-\d{6}-[a-f0-9]{6}$/;
export const adDir = (id: string) => (ID.test(id) ? path.join(ADS_DIR, id) : null);

/** Same fingerprint as `Ad.asset` in worker/store.py, so we can show the picture of each shot. */
function pictureName(p: Project, s: Project['shots'][number] & { seed?: number }) {
  const prompt = `Professional advertising photo. ${p.world} ${s.scene} Natural light, real materials, no text, no logos.`;
  const q = JSON.stringify;
  const text = `{"height": 1280, "model": "zimage", "prompt": ${q(prompt)}, "seed": ${s.seed}, "width": 704}`;
  return `${createHash('sha256').update(text).digest('hex').slice(0, 16)}.png`;
}

export async function getAd(id: string): Promise<Ad | null> {
  const dir = adDir(id);
  if (!dir) return null;
  let ad: Ad;
  try {
    ad = JSON.parse(await readFile(path.join(dir, 'ad.json'), 'utf8'));
  } catch {
    return null;
  }
  // Sample ads from the first version have no video name.
  if (!ad.video && existsSync(path.join(dir, 'ad.mp4'))) Object.assign(ad, { video: 'ad.mp4', cover: 'cover.jpg' });
  ad.title = ad.title.replace(/[*#`]+/g, '').replace(/\s+/g, ' ').trim() || 'Untitled';
  // Deleted pictures are gone from the list, and an image chat shows its newest picture that is left.
  if (ad.images) ad.images = ad.images.filter(n => existsSync(path.join(dir, 'assets', n)));
  if (ad.kind === 'image') ad.cover = ad.images?.at(-1) ?? null;
  for (const s of ad.project?.shots ?? []) {
    const name = s.file ?? (s.kind === 'scene' ? pictureName(ad.project!, s) : ad.photo);
    const folder = s.file ? 'uploads' : s.kind === 'scene' ? 'assets' : '.';
    s.picture = name && existsSync(path.join(dir, folder, name)) ? name : null;
  }
  const run = lastRun(id);
  const talk = ad.chat && !ad.started;                // only a conversation so far: nothing can be missing
  const status = run.state === 'making' ? 'making' : !talk && (run.state === 'failed' || (!ad.video && ad.kind !== 'image')) ? 'failed' : 'ready';
  return { ...ad, video: ad.video ?? null, cover: ad.cover ?? null, sample: ad.sample ?? false, status, steps: run.steps,
    error: status === 'failed' ? run.error ?? 'This ad was not finished.' : null };
}

/** Everything the chat screen of one ad shows. */
export async function getThread(id: string): Promise<Thread | null> {
  const ad = await getAd(id);
  if (!ad) return null;
  const turns = chatTurns(id);
  const last = turns.at(-1);
  if (last?.state === 'done' && !last.reply) last.reply = ad.reply ?? null;      // chats from before replies were kept
  for (const t of turns) if (t.image && !existsSync(path.join(adDir(id)!, 'assets', t.image))) t.deleted = true;
  const first = queue()[0];
  const inLine = ad.status === 'making' && first?.status === 'running' && first.adId !== id;
  return { ad, turns, workerOn: workerOn(), inLine };
}

async function allAds() {
  const names = await readdir(ADS_DIR).catch(() => [] as string[]);
  const ads = (await Promise.all(names.map(getAd))).filter((a): a is Ad => a !== null);
  return ads.sort((a, b) => b.createdAt.localeCompare(a.createdAt));
}

/** Every conversation, also those that never became an ad, with the words to search in. */
export async function listHistory(): Promise<HistoryItem[]> {
  return (await allAds()).map(a => {
    const said = chatTurns(a.id).map(t => t.say);
    const title = a.chat && !a.started ? said[0] ?? 'New chat' : a.title;
    return { id: a.id, title, createdAt: a.createdAt, cover: a.cover, status: a.status, text: [title, a.input, a.details ?? '', ...said].join(' ') };
  });
}

export async function listAds(): Promise<Ad[]> {
  const ads = await allAds();
  // The gallery needs only the small facts.
  return ads.filter(a => !a.chat || a.started).map(({ project: _p, ideas: _i, ...a }) => a);
}

export type NewAd = { prompt: string; language: string; seconds: number; voiceName: string; voiceEngine: string; voiceOn: boolean; musicOn: boolean; captionsOn: boolean; aiLabel: boolean; mood: string; make: string; imageSize: string; imageQuality: string; writer: string; reasoning: boolean; photo: { ext: string; data: Buffer } | null };

export async function createAd(n: NewAd): Promise<Ad> {
  const now = new Date();
  const p = (x: number) => String(x).padStart(2, '0');
  const id = `${now.getFullYear()}${p(now.getMonth() + 1)}${p(now.getDate())}-${p(now.getHours())}${p(now.getMinutes())}${p(now.getSeconds())}-${randomBytes(3).toString('hex')}`;
  const dir = path.join(ADS_DIR, id);
  await mkdir(dir, { recursive: true });
  const photo = n.photo ? `photo.${n.photo.ext}` : null;
  if (n.photo && photo) await writeFile(path.join(dir, photo), n.photo.data);
  const ad = { id, title: 'New ad', input: 'New ad', details: '', chat: true, started: false, language: n.language, seconds: n.seconds,
    voiceName: n.voiceName, voiceEngine: n.voiceEngine, voiceOn: n.voiceOn, musicOn: n.musicOn, captionsOn: n.captionsOn, aiLabel: n.aiLabel, mood: n.mood, make: n.make, imageSize: n.imageSize, imageQuality: n.imageQuality, writer: n.writer, reasoning: n.reasoning, photo, sample: false, createdAt: now.toISOString() };
  await writeFile(path.join(dir, 'ad.tmp'), JSON.stringify(ad, null, 2), 'utf8');
  await rename(path.join(dir, 'ad.tmp'), path.join(dir, 'ad.json'));
  // The worker first reads the message: a greeting gets an answer, a product gets an ad.
  addRun(id, 'chat', n.writer === '4b' ? 'qwen' : 'qwen9', { say: n.prompt, writer: n.writer, reasoning: n.reasoning, make: n.make, imageSize: n.imageSize, imageQuality: n.imageQuality });
  return (await getAd(id))!;
}

/** The whole chat: its video, its pictures and its messages. Throws Busy while something of it is being made. */
export async function deleteAd(id: string) {
  const dir = adDir(id)!;
  forget(id);
  await rm(dir, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
}

/** One picture. The name must be one of this ad's own pictures. */
export async function deletePicture(id: string, name: string) {
  await rm(path.join(adDir(id)!, 'assets', name), { force: true, maxRetries: 5, retryDelay: 200 });
}

export async function saveUpload(id: string, ext: string, data: Buffer) {
  const folder = path.join(adDir(id)!, 'uploads');
  await mkdir(folder, { recursive: true });
  const name = `${createHash('sha256').update(data).digest('hex').slice(0, 16)}.${ext}`;
  await writeFile(path.join(folder, name), data);
  return name;
}
