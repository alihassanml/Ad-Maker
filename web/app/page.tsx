import { activeAd, workerOn } from '@/lib/queue';
import NewChat from './new-chat';

export const dynamic = 'force-dynamic';

export default function Page() {
  return <NewChat workerOnAtStart={workerOn()} activeAtStart={activeAd()} />;
}
