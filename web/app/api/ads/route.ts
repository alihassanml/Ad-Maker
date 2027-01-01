import { createAd, listAds } from '@/lib/ads';
import { bad, foreign } from '@/lib/http';
import { activeAd, workerOn } from '@/lib/queue';
import { IMAGE_SIZES, LANGUAGES, MAKES, QUALITIES, MOODS, VOICE_MODELS, voiceFor, WRITERS } from '@/lib/types';

export const dynamic = 'force-dynamic';
const TYPES: Record<string, string> = { 'image/jpeg': 'jpg', 'image/png': 'png', 'image/webp': 'webp' };
export async function GET() {
  return Response.json({ ads: await listAds(), workerOn: workerOn(), active: activeAd() });
}

export async function POST(req: Request) {
  if (foreign(req)) return bad('Not allowed', 403);
  const form = await req.formData().catch(() => null);
  if (!form) return bad('The form could not be read.');
  const get = (k: string, max: number) => String(form.get(k) ?? '').trim().slice(0, max);
  const prompt = get('prompt', 6000).replace(/\r\n/g, '\n'), language = get('language', 5) || 'en';
  const seconds = Number(get('seconds', 3) || 20);
  const writer = get('writer', 5) || '9b', reasoning = form.get('reasoning') === 'on';
  if (!Object.hasOwn(WRITERS, writer) || !Object.hasOwn(LANGUAGES, language) || ![15, 20, 30].includes(seconds)) return bad('One of the options is not valid.');
  const model = get('voiceModel', 20);
  if (model && !(Object.hasOwn(VOICE_MODELS, model) && VOICE_MODELS[model].languages.includes(language))) return bad('This voice model cannot speak this language.');
  const { engine: voiceEngine, speaker: voiceName } = voiceFor(language, model, get('voice', 20));
  const mood = get('mood', 12) || 'cheerful';
  if (!MOODS.includes(mood)) return bad('One of the options is not valid.');
  const make = get('make', 6) || 'auto';
  if (!Object.hasOwn(MAKES, make)) return bad('One of the options is not valid.');
  const imageSize = get('imageSize', 10) || 'auto', imageQuality = get('imageQuality', 10) || 'standard';
  if (!Object.hasOwn(IMAGE_SIZES, imageSize) || !Object.hasOwn(QUALITIES, imageQuality)) return bad('One of the options is not valid.');
  const file = make === 'image' ? null : form.get('photo');            // a picture is made from words only
  let photo = null;
  if (file instanceof File && file.size > 0) {
    const ext = TYPES[file.type];
    if (!ext) return bad('Use a JPG, PNG or WebP photo.');
    if (file.size > 20 * 1024 * 1024) return bad('The photo is too big. The limit is 20 MB.');
    photo = { ext, data: Buffer.from(await file.arrayBuffer()) };
  }
  if (!prompt) return bad('Write a message.');
  return Response.json(await createAd({ prompt, language, seconds, voiceName, voiceEngine, voiceOn: form.get('voiceOn') !== 'off', musicOn: form.get('musicOn') !== 'off',
    captionsOn: form.get('captionsOn') !== 'off', aiLabel: form.get('aiLabel') === 'on', mood, make, imageSize, imageQuality, writer, reasoning, photo }), { status: 201 });
}
