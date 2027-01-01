import { notFound } from 'next/navigation';
import { getThread } from '@/lib/ads';
import AdChat from './ad-chat';

export const dynamic = 'force-dynamic';

export default async function AdPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const thread = await getThread(id);
  if (!thread) notFound();
  return <AdChat key={id} first={thread} />;
}
