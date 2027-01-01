'use client';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useCallback, useEffect, useRef, useState } from 'react';
import { STEP_NAMES, type Ad } from '@/lib/types';
import Icon from '../icons';
import TopBar from '../top-bar';
import Viewer from '../viewer';
import CardMenu from './card-menu';

const when = (iso: string) => new Date(iso).toLocaleString('en-GB', { day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' });
const doing = (ad: Ad) => STEP_NAMES[(ad.steps.find(s => s.status === 'running') ?? ad.steps.find(s => s.status === 'waiting'))?.step ?? 'start'];

/** One thing in the gallery: the video of an ad, or one picture. picture = its file name. */
type Card = { ad: Ad; kind: 'video' | 'image'; picture: string | null };
const key = (c: Card) => `${c.ad.id}/${c.picture ?? ''}`;

function cardsOf(ad: Ad): Card[] {
  const pictures: Card[] = [...(ad.images ?? [])].reverse().map(picture => ({ ad, kind: 'image', picture }));
  // A chat of pictures has no card of its own once there is a picture, or when all of them were deleted.
  if (ad.kind === 'image') return pictures.length || ad.status === 'ready' ? pictures : [{ ad, kind: 'image', picture: null }];
  return [{ ad, kind: 'video', picture: null }, ...pictures];
}
const file = (c: Card) => c.picture ?? (c.kind === 'video' ? c.ad.video : null);
const url = (c: Card, name: string) => `/api/ads/${c.ad.id}/${name}`;

/** What Delete removes for this card, in words the user can check before saying yes. */
function removal(c: Card) {
  const pictures = c.ad.images?.length ?? 0;
  if (c.picture) {
    const last = c.ad.kind === 'image' && pictures === 1;
    return { whole: last, title: 'Delete this picture?', text: last ? 'The picture and its chat are removed. This cannot be undone.' : 'Only this picture is removed. This cannot be undone.' };
  }
  const also = pictures ? `, its chat and its ${pictures} ${pictures === 1 ? 'picture' : 'pictures'}` : ' and its chat';
  return c.kind === 'video'
    ? { whole: true, title: 'Delete this ad?', text: `The video${also} are removed. This cannot be undone.` }
    : { whole: true, title: 'Delete this chat?', text: 'The chat is removed. This cannot be undone.' };
}

const FILTERS = { all: 'All', video: 'Videos', image: 'Images' } as const;

export default function Gallery({ first }: { first: Ad[] }) {
  const router = useRouter();
  const [ads, setAds] = useState(first);
  const [filter, setFilter] = useState<keyof typeof FILTERS>('all');
  const [openKey, setOpenKey] = useState<string | null>(null);
  const [asked, setAsked] = useState<Card | null>(null);
  const [error, setError] = useState('');
  const confirm = useRef<HTMLDialogElement>(null);

  const load = useCallback(async () => {
    const r = await fetch('/api/ads').catch(() => null);
    if (r?.ok) setAds((await r.json()).ads);
  }, []);
  useEffect(() => {
    const t = setInterval(load, 3000);
    return () => clearInterval(t);
  }, [load]);
  useEffect(() => { if (asked) confirm.current?.showModal(); else confirm.current?.close(); }, [asked]);

  const all = ads.flatMap(cardsOf);
  const cards = all.filter(c => filter === 'all' || c.kind === filter);
  const opened = all.find(c => key(c) === openKey) ?? null;
  const chat = (c: Card) => router.push(`/ad/${c.ad.id}`);
  // A card with something to see opens it. One that is still being made, or failed, opens its chat.
  const open = (c: Card) => (file(c) ? setOpenKey(key(c)) : chat(c));

  async function remove(c: Card) {
    const { whole } = removal(c);
    setAsked(null); setError('');
    const r = await fetch(`/api/ads/${c.ad.id}${whole ? '' : `?picture=${c.picture}`}`, { method: 'DELETE' }).catch(() => null);
    if (!r?.ok) { setError(r ? (await r.json().catch(() => ({}))).error ?? 'It could not be deleted.' : 'The app is not answering.'); return; }
    setOpenKey(null);
    if (whole) window.dispatchEvent(new CustomEvent('ad-deleted', { detail: `/ad/${c.ad.id}` }));
    await load();
  }

  return (
    <main className="flex min-h-0 min-w-0 flex-col">
      <TopBar title="Gallery" note={all.length > 0 && `${all.length} saved`}>
        <Link href="/" className="btn-bar btn-bar-main"><Icon name="plus" className="size-4" />New ad</Link>
      </TopBar>
      <div className="page-body">
        <div className="mb-6 inline-flex gap-1 rounded-xl bg-mist p-1" role="group" aria-label="Show">
          {Object.entries(FILTERS).map(([k, name]) => (
            <button key={k} type="button" aria-pressed={filter === k} onClick={() => setFilter(k as keyof typeof FILTERS)}
              className="rounded-lg px-4 py-1.5 text-sm text-soft aria-pressed:bg-white aria-pressed:font-semibold aria-pressed:text-ink aria-pressed:shadow-sm">
              {name} <span className="tabular-nums">{k === 'all' ? all.length : all.filter(c => c.kind === k).length}</span>
            </button>
          ))}
        </div>
        {error && <p className="mb-4 text-bad" role="alert">{error}</p>}

        {cards.length === 0 ? <p className="rounded-2xl bg-mist px-6 py-16 text-center text-soft">Nothing here yet. <Link href="/" className="underline">Make something</Link> and it is saved here.</p> : (
          <ul className="grid grid-cols-2 gap-x-4 gap-y-6 md:grid-cols-[repeat(auto-fill,minmax(14rem,1fr))] md:gap-x-5">
            {cards.map(c => {
              const title = c.ad.title, name = file(c), thumb = c.picture ?? c.ad.cover;
              return (
                <li key={key(c)} className="min-w-0">
                  <button type="button" onClick={() => open(c)} aria-label={`Open ${title}`}
                    className="group relative block aspect-4/5 w-full overflow-hidden rounded-xl border border-line bg-mist text-soft">
                    {thumb
                      ? <img src={url(c, thumb)} alt="" loading="lazy" className="size-full object-cover transition-transform duration-300 group-hover:scale-105" />
                      : c.ad.status === 'making'
                        ? <span className="skeleton flex size-full items-center justify-center p-4">{doing(c.ad)}</span>
                        : <span className="flex size-full items-center justify-center p-4 text-bad">{c.ad.error ?? 'Not finished'}</span>}
                    {c.kind === 'video' && name && <span className="absolute inset-0 m-auto flex size-12 items-center justify-center rounded-full bg-ink/60 text-white"><Icon name="play" /></span>}
                  </button>
                  <div className="mt-2 flex items-start gap-1">
                    <div className="min-w-0 flex-1">
                      <h3 dir="auto" title={title} className="truncate font-semibold">{title}</h3>
                      <p suppressHydrationWarning className="truncate text-sm text-soft">{c.ad.status === 'making' && !c.picture ? doing(c.ad) : c.ad.sample ? 'Sample, made without AI' : when(c.ad.createdAt)}</p>
                    </div>
                    <CardMenu label={title} items={[
                      ...(name ? [{ name: 'Open', icon: 'image' as const, run: () => open(c) }] : []),
                      { name: 'Open chat', icon: 'chat' as const, run: () => chat(c) },
                      ...(name ? [{ name: 'Download', icon: 'download' as const, href: `${url(c, name)}?download` }] : []),
                      { name: 'Delete', icon: 'trash' as const, danger: true, run: () => setAsked(c) },
                    ]} />
                  </div>
                </li>
              );
            })}
          </ul>
        )}
      </div>

      <Viewer shown={opened && file(opened) ? { title: opened.ad.title, src: url(opened, file(opened)!), video: opened.kind === 'video', poster: opened.ad.cover ? url(opened, opened.ad.cover) : undefined } : null} close={() => setOpenKey(null)}
        actions={opened && <>
          <button type="button" onClick={() => chat(opened)} className="inline-flex h-10 items-center gap-2 rounded-lg px-3 text-sm font-semibold hover:bg-white/15"><Icon name="chat" /><span className="max-sm:hidden">Open chat</span></button>
          <button type="button" onClick={() => { setOpenKey(null); setAsked(opened); }} className="inline-flex h-10 items-center gap-2 rounded-lg px-3 text-sm font-semibold hover:bg-white/15"><Icon name="trash" /><span className="max-sm:hidden">Delete</span></button>
        </>} />

      <dialog ref={confirm} onClose={() => setAsked(null)} aria-label="Confirm delete"
        className="m-auto w-[min(26rem,calc(100%-2rem))] rounded-2xl border border-line bg-white p-6 text-base text-ink shadow-2xl backdrop:bg-ink/40">
        {asked && <>
          <h2 className="text-xl">{removal(asked).title}</h2>
          <p className="mt-2 text-soft">{removal(asked).text}</p>
          <div className="mt-6 flex justify-end gap-2">
            <button type="button" className="btn-quiet" onClick={() => setAsked(null)}>Cancel</button>
            <button type="button" className="btn min-h-10 bg-bad hover:bg-bad/85" onClick={() => remove(asked)}>Delete</button>
          </div>
        </>}
      </dialog>
    </main>
  );
}
