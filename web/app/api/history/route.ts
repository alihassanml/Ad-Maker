import { listHistory } from '@/lib/ads';

export const dynamic = 'force-dynamic';

export async function GET() {
  return Response.json(await listHistory());
}
