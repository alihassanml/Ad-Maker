import { execFile } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { readdir, readFile, stat, statfs } from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { promisify } from 'node:util';
import { adDir } from './ads';
import { queue, workerOn } from './queue';
import type { Machine } from './types';

const ROOT = path.resolve(process.cwd(), '..');
const MODELS = process.env.AI_MODELS ?? path.join(ROOT, 'models');
const HF = process.env.HF_HOME ?? path.join(ROOT, 'hf');

// Read once, when this server starts. Empty in development, where the page updates itself already.
const BUILD = (() => {
  try { return readFileSync(path.join(process.cwd(), process.env.AD_DIST || '.next', 'BUILD_ID'), 'utf8').trim(); } catch { return ''; }
})();

// The GPU memory numbers are the same as needs_mb in worker/models.py.
const INSTALLED = [
  { name: 'Qwen 3.5 9B', job: 'Writes the ad', needsMb: 5500, files: [path.join(MODELS, 'Qwen3.5-9B-GGUF')] },
  { name: 'Qwen 3.5 4B', job: 'Writes the ad', needsMb: 4000, files: [path.join(MODELS, 'Qwen3.5-4B-GGUF')] },
  { name: 'Z-Image Turbo', job: 'Pictures', needsMb: 5500, files: [path.join(MODELS, 'Z-Image-Turbo'), path.join(MODELS, 'Z-Image-Turbo-GGUF')] },
  { name: 'Wan 2.2 5B', job: 'AI video', needsMb: 6000, files: [path.join(MODELS, 'Wan2.2-TI2V-5B-Diffusers'), path.join(MODELS, 'Wan2.2-TI2V-5B-GGUF')] },
  { name: 'Stable Audio Open', job: 'Music and sounds', needsMb: 4500, files: [path.join(MODELS, 'stable-audio-open-1.0')] },
  { name: 'Libra TTS', job: 'Voice', needsMb: 3500, files: [path.join(MODELS, 'Libra-TTS')] },
  { name: 'Audio8 TTS', job: 'Voice', needsMb: 3500, files: [path.join(MODELS, 'Audio8-TTS-Realistic-Air')] },
  { name: 'NeuTTS Mini', job: 'Voice', needsMb: 3500, files: [path.join(HF, 'hub', 'models--neuphonic--neutts-mini-1')] },
  { name: 'TinyVoca', job: 'Voice', needsMb: 3500, files: [path.join(MODELS, 'tiny-voca-indic-30m')] },
  { name: 'Whisper large v3 turbo', job: 'Caption timing', needsMb: 2500, files: [path.join(MODELS, 'whisper-large-v3-turbo')] },
];

/** Bytes of all files in a folder. 0 if the folder is missing. */
async function size(folder: string): Promise<number> {
  const entries = await readdir(folder, { withFileTypes: true }).catch(() => []);
  const sizes = await Promise.all(entries.map(e => {
    const full = path.join(folder, e.name);
    return e.isDirectory() ? size(full) : stat(full).then(s => s.size, () => 0);
  }));
  return sizes.reduce((a, b) => a + b, 0);
}

// Model folders rarely change, and the Settings page asks every few seconds.
let cache: { at: number; models: Machine['models'] } | undefined;
async function models() {
  if (!cache || Date.now() - cache.at > 60_000) {
    const list = await Promise.all(INSTALLED.map(async ({ files, ...m }) => {
      const sizes = await Promise.all(files.map(size));
      return { ...m, installed: sizes.every(Boolean), bytes: sizes.reduce((a, b) => a + b, 0) };
    }));
    cache = { at: Date.now(), models: list };
  }
  return cache.models;
}

// The side bar and the Settings page both ask; one reading a second is enough for all of them.
let last: { at: number; gpu: Promise<Machine['gpu']> } | undefined;
function gpu() {
  if (!last || Date.now() - last.at > 1000) last = { at: Date.now(), gpu: readGpu() };
  return last.gpu;
}

async function readGpu(): Promise<Machine['gpu']> {
  try {
    const { stdout } = await promisify(execFile)('nvidia-smi', ['--query-gpu=name,memory.used,memory.total,utilization.gpu,temperature.gpu',
      '--format=csv,noheader,nounits'], { timeout: 10_000, windowsHide: true });
    const [name, used, total, load, temperature] = stdout.split('\n')[0].split(',').map(s => s.trim());
    return { name, usedMb: Number(used), totalMb: Number(total), load: Number(load), temperature: Number(temperature) };
  } catch {
    return null;
  }
}

async function title(adId: string) {
  const dir = adDir(adId);
  const ad = dir ? await readFile(path.join(dir, 'ad.json'), 'utf8').then(JSON.parse, () => null) : null;
  return String(ad?.title ?? adId);
}

export async function machine(): Promise<Machine> {
  const jobs = await Promise.all(queue().map(async j => ({ ...j, title: await title(j.adId) })));
  const disk = await statfs(ROOT).then(d => ({ free: d.bavail * d.bsize, total: d.blocks * d.bsize }), () => null);
  return { gpu: await gpu(), ram: { free: os.freemem(), total: os.totalmem() }, disk, workerOn: workerOn(), build: BUILD, queue: jobs, models: await models() };
}
