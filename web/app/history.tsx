'use client';
import { useRouter } from 'next/navigation';
import { useRef, useState, type KeyboardEvent } from 'react';
import type { HistoryItem } from '@/lib/types';
import Icon from './icons';

const when = (iso: string) => new Date(iso).toLocaleString('en-GB', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });

/** The History button and its popup: search all earlier chats and open one. */
export default function History() {
  const router = useRouter();
  const dialog = useRef<HTMLDialogElement>(null);
  const [items, setItems] = useState<HistoryItem[] | null>(null);
  const [search, setSearch] = useState('');
  const [at, setAt] = useState(0);
  const found = (items ?? []).filter(i => i.text.toLowerCase().includes(search.trim().toLowerCase()));

  async function open() {
    setSearch(''); setAt(0);
    dialog.current?.showModal();
    const r = await fetch('/api/history').catch(() => null);
    setItems(r?.ok ? await r.json() : []);
  }
  function pick(item: HistoryItem) {
    dialog.current?.close();
    router.push(`/ad/${item.id}`);
  }
  function keys(e: KeyboardEvent<HTMLInputElement>) {
    if (e.key === 'Enter' && found[at]) { e.preventDefault(); pick(found[at]); return; }
    const step = e.key === 'ArrowDown' ? 1 : e.key === 'ArrowUp' ? -1 : 0;
    if (!step || !found.length) return;
    e.preventDefault();
    const next = (at + step + found.length) % found.length;
    setAt(next);
    document.getElementById(`history-${found[next].id}`)?.scrollIntoView({ block: 'nearest' });
  }

  return (
    <>
      <button type="button" className="btn-bar" aria-label="History" aria-haspopup="dialog" onClick={open}>
        <Icon name="history" className="size-4" /><span className="max-sm:hidden">History</span>
      </button>
      <dialog ref={dialog} aria-label="History" onClick={e => { if (e.target === e.currentTarget) dialog.current?.close(); }}
        className="mx-auto mb-auto mt-[12vh] w-[min(40rem,calc(100%-2rem))] max-w-none overflow-hidden rounded-2xl border border-line bg-white p-0 text-base text-ink shadow-2xl backdrop:bg-ink/40">
        <div className="flex max-h-[70vh] flex-col">
          <div className="flex items-center gap-3 border-b border-line py-2 pl-4 pr-2">
            <Icon name="search" className="size-5 text-soft" />
            <input type="text" value={search} onChange={e => { setSearch(e.target.value); setAt(0); }} onKeyDown={keys} dir="auto"
              aria-label="Search history" placeholder="Search your chats and ads" className="h-11 min-w-0 flex-1 bg-transparent outline-none placeholder:text-soft" />
            <button type="button" aria-label="Close" className="btn-icon hover:bg-mist" onClick={() => dialog.current?.close()}><Icon name="close" /></button>
          </div>
          <ul className="min-h-40 overflow-y-auto p-2">
            {found.map((item, i) => (
              <li key={item.id} id={`history-${item.id}`}>
                <button type="button" onClick={() => pick(item)} onMouseEnter={() => setAt(i)}
                  className={`flex w-full items-center gap-3 rounded-xl px-3 py-2 text-left ${i === at ? 'bg-mist' : ''}`}>
                  {item.cover
                    ? <img src={`/api/ads/${item.id}/${item.cover}`} alt="" loading="lazy" className="h-14 w-8 shrink-0 rounded-md object-cover" />
                    : <span className="flex h-14 w-8 shrink-0 items-center justify-center rounded-md bg-line text-soft"><Icon name="chat" className="size-4" /></span>}
                  <span className="min-w-0 flex-1">
                    <span dir="auto" className="block truncate">{item.title}</span>
                    <span suppressHydrationWarning className="block text-sm text-soft">{when(item.createdAt)}{item.status === 'making' ? ', being made' : ''}</span>
                  </span>
                </button>
              </li>
            ))}
            {items === null ? <li className="skeleton m-1 h-14 rounded-xl" /> : found.length === 0 && (
              <li className="px-3 py-10 text-center text-soft">{items.length ? 'Nothing matches your search.' : 'No chats yet.'}</li>
            )}
          </ul>
        </div>
      </dialog>
    </>
  );
}
