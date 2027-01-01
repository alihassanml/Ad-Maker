'use client';
import { useState } from 'react';
import Icon from '../icons';

type Item = { name: string; icon: 'image' | 'chat' | 'download' | 'trash'; href?: string; run?: () => void; danger?: boolean };

/** The three dots of a card and their list. */
export default function CardMenu({ label, items }: { label: string; items: Item[] }) {
  const [open, setOpen] = useState(false);
  const row = 'flex w-full items-center gap-3 rounded-lg px-3 py-2 text-left text-sm text-ink no-underline hover:bg-mist';
  return (
    <div className="relative shrink-0" onBlur={e => { if (!e.currentTarget.contains(e.relatedTarget)) setOpen(false); }} onKeyDown={e => { if (e.key === 'Escape') setOpen(false); }}>
      <button type="button" className="btn-tool size-8" title="Options" aria-label={`Options for ${label}`} aria-haspopup="true" aria-expanded={open}
        onClick={e => { e.currentTarget.focus(); setOpen(!open); }}>
        <Icon name="more" />
      </button>
      {open && (
        <ul className="absolute bottom-full right-0 z-10 mb-1 w-44 rounded-xl border border-line bg-white p-1 shadow-xl">
          {items.map(item => (
            <li key={item.name}>
              {item.href
                ? <a className={row} href={item.href} onClick={() => setOpen(false)}><Icon name={item.icon} className="size-4" />{item.name}</a>
                : <button type="button" className={`${row} ${item.danger ? 'text-bad' : ''}`} onClick={() => { setOpen(false); item.run!(); }}><Icon name={item.icon} className="size-4" />{item.name}</button>}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
