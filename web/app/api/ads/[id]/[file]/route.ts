import { createReadStream, existsSync } from 'node:fs';
import { stat } from 'node:fs/promises';
import path from 'node:path';
import { Readable } from 'node:stream';
import { adDir, getAd } from '@/lib/ads';

const TYPES: Record<string, string> = { mp4: 'video/mp4', mov: 'video/quicktime', webm: 'video/webm', jpg: 'image/jpeg', png: 'image/png', webp: 'image/webp' };

/** Only these names are allowed, each in its own folder. Nothing else can be opened. */
function folderOf(file: string) {
  if (/^(ad|video_r\d+)\.mp4$|^(cover|cover_r\d+)\.jpg$|^photo\.(jpg|png|webp)$/.test(file)) return ['.'];
  if (/^[a-f0-9]{16}\.(png|jpg|webp|mp4|mov|webm)$/.test(file)) return ['uploads', 'assets'];
  return null;
}

export async function GET(req: Request, { params }: { params: Promise<{ id: string; file: string }> }) {
  const { id, file } = await params;
  const dir = adDir(id);
  const folders = folderOf(file);
  const type = TYPES[path.extname(file).slice(1)];
  if (!dir || !folders || !type) return new Response('Not found', { status: 404 });
  const full = folders.map(f => path.join(dir, f, file)).find(existsSync) ?? '';
  const info = await stat(full).catch(() => null);
  if (!info) return new Response('Not found', { status: 404 });

  const headers: Record<string, string> = { 'Content-Type': type, 'Accept-Ranges': 'bytes', 'Cache-Control': 'no-cache' };
  if (new URL(req.url).searchParams.has('download')) {
    const name = encodeURIComponent(`${(await getAd(id))?.title ?? 'ad'}${path.extname(file)}`);
    headers['Content-Disposition'] = `attachment; filename="ad${path.extname(file)}"; filename*=UTF-8''${name}`;
  }
  // Video players ask for parts of the file, so jumping in the video works.
  let start = 0, end = info.size - 1, status = 200;
  const m = /^bytes=(\d*)-(\d*)$/.exec(req.headers.get('range') ?? '');
  if (m && (m[1] || m[2])) {
    if (m[1]) { start = Number(m[1]); if (m[2]) end = Math.min(end, Number(m[2])); }
    else start = Math.max(0, info.size - Number(m[2]));
    if (start > end) return new Response(null, { status: 416, headers: { 'Content-Range': `bytes */${info.size}` } });
    status = 206;
    headers['Content-Range'] = `bytes ${start}-${end}/${info.size}`;
  }
  headers['Content-Length'] = String(end - start + 1);
  return new Response(Readable.toWeb(createReadStream(full, { start, end })) as ReadableStream, { status, headers });
}
