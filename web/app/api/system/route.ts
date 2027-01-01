import { machine } from '@/lib/system';

export const dynamic = 'force-dynamic';

export async function GET() {
  return Response.json(await machine());
}
