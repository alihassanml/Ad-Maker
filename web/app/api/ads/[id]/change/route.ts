import { getAd } from '@/lib/ads';
import { bad, foreign } from '@/lib/http';
import { addRun, Busy, cancel } from '@/lib/queue';
import { IMAGE_SIZES, MAKES, QUALITIES, WRITERS } from '@/lib/types';

/** Body: { changes: [...] } or { say: "make the start faster" } or { action: "start" | "cancel" }, plus the chosen writer and reasoning. */
export async function POST(req: Request, { params }: { params: Promise<{ id: string }> }) {
  if (foreign(req)) return bad('Not allowed', 403);
  const { id } = await params;
  const ad = await getAd(id);
  if (!ad) return bad('Ad not found', 404);
  const body = await req.json().catch(() => null) as { changes?: unknown; say?: unknown; action?: unknown; writer?: unknown; reasoning?: unknown; make?: unknown; imageSize?: unknown; imageQuality?: unknown } | null;
  const writer = typeof body?.writer === 'string' && Object.hasOwn(WRITERS, body.writer) ? body.writer : ad.writer ?? '9b';
  const make = typeof body?.make === 'string' && Object.hasOwn(MAKES, body.make) ? body.make : ad.make ?? 'auto';
  const pick = (v: unknown, from: object, now: string) => (typeof v === 'string' && Object.hasOwn(from, v) ? v : now);
  const imageSize = pick(body?.imageSize, IMAGE_SIZES, ad.imageSize ?? 'auto'), imageQuality = pick(body?.imageQuality, QUALITIES, ad.imageQuality ?? 'standard');
  const chosen = { writer, make, imageSize, imageQuality, reasoning: typeof body?.reasoning === 'boolean' ? body.reasoning : !!ad.reasoning };
  try {
    if (body?.action === 'cancel') cancel(id);
    else if (body?.action === 'start') addRun(id, 'start', 'code', chosen);
    else if (typeof body?.say === 'string' && body.say.trim()) {
      if (!ad.project && !(ad.chat && !ad.started) && ad.kind !== 'image' && ad.status !== 'making') return bad('This ad has no script yet.');
      addRun(id, 'chat', writer === '4b' ? 'qwen' : 'qwen9', { say: body.say.trim().slice(0, 6000), ...chosen });
    } else if (Array.isArray(body?.changes) && body.changes.length > 0 && body.changes.length <= 100) {
      const changes = body.changes.map(c => ({ op: String(c?.op ?? ''), shot: Number.isInteger(c?.shot) ? c.shot : 0, value: String(c?.value ?? '').slice(0, 1500) }));
      addRun(id, 'change', 'code', { changes, ...chosen });
    } else return bad('Nothing to change.');
  } catch (e) {
    if (e instanceof Busy) return bad(e.message, 409);
    throw e;
  }
  return Response.json({ ok: true });
}
