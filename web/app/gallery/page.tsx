import { listAds } from '@/lib/ads';
import Gallery from './gallery';

export const dynamic = 'force-dynamic';

export default async function Page() {
  return <Gallery first={await listAds()} />;
}
