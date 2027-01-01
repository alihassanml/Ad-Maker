import { deleteAd, deletePicture, getAd, getThread } from '@/lib/ads';
import { bad, foreign } from '@/lib/http';
import { Busy } from '@/lib/queue';

export const dynamic = 'force-dynamic';

export async function GET(_: Request, { params }: { params: Promise<{ id: string }> }) {
  const thread = await getThread((await params).id);
  return thread ? Response.json(thread) : bad('Ad not found', 404);
}

/** Deletes the whole ad with its chat, or with ?picture=name only that picture. */
export async function DELETE(req: Request, { params }: { params: Promise<{ id: string }> }) {
  if (foreign(req)) return bad('Not allowed', 403);
  const { id } = await params;
  const ad = await getAd(id);
  if (!ad) return bad('Ad not found', 404);
  const picture = new URL(req.url).searchParams.get('picture');
  try {
    if (picture === null) await deleteAd(id);
    else if (ad.images?.includes(picture)) await deletePicture(id, picture);
    else return bad('Picture not found', 404);
  } catch (e) {
    if (e instanceof Busy) return bad(e.message, 409);
    if (['EBUSY', 'EPERM', 'ENOTEMPTY'].includes((e as NodeJS.ErrnoException).code ?? '')) return bad('A file is still in use. Close it and try again.', 409);
    throw e;
  }
  return Response.json({ ok: true });
}
