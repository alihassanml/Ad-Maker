import { getAd, saveUpload } from '@/lib/ads';
import { bad, foreign } from '@/lib/http';

const TYPES: Record<string, string> = { 'image/jpeg': 'jpg', 'image/png': 'png', 'image/webp': 'webp', 'video/mp4': 'mp4', 'video/quicktime': 'mov', 'video/webm': 'webm' };

/** Saves the file. It is used only after the user saves the change. */
export async function POST(req: Request, { params }: { params: Promise<{ id: string }> }) {
  if (foreign(req)) return bad('Not allowed', 403);
  const { id } = await params;
  if (!(await getAd(id))) return bad('Ad not found', 404);
  const file = (await req.formData().catch(() => null))?.get('file');
  if (!(file instanceof File) || !file.size) return bad('Choose a file.');
  const ext = TYPES[file.type];
  if (!ext) return bad('Use a JPG, PNG or WebP picture, or an MP4, MOV or WebM video.');
  if (file.size > 300 * 1024 * 1024) return bad('The file is too big. The limit is 300 MB.');
  return Response.json({ name: await saveUpload(id, ext, Buffer.from(await file.arrayBuffer())) });
}
