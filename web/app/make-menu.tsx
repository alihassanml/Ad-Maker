'use client';
import { useState } from 'react';
import { MAKES } from '@/lib/types';
import Icon from './icons';

const ICONS = { auto: 'auto', video: 'video', image: 'image' } as const;

/** Drop-down with an icon for each choice: what a message should make. */
export default function MakeMenu({ value, change }: { value: string; change: (make: string) => void }) {
  const [open, setOpen] = useState(false);
  const row = (k: string) => (
    <>
      <Icon name={ICONS[k as keyof typeof ICONS]} />
      <span className="min-w-0 flex-1">{MAKES[k].name}<span className="block text-sm text-soft">{MAKES[k].note}</span></span>
    </>
  );
  return (
    <div className="relative" onBlur={e => { if (!e.currentTarget.contains(e.relatedTarget)) setOpen(false); }} onKeyDown={e => { if (e.key === 'Escape') setOpen(false); }}>
      <button type="button" aria-haspopup="true" aria-expanded={open} aria-label={`Make: ${MAKES[value].name}`} onClick={() => setOpen(!open)}
        className="flex min-h-12 w-full items-center gap-3 rounded-xl border border-line bg-white px-3 py-2.5 text-left">
        {row(value)}<Icon name="down" className="size-4" />
      </button>
      {open && (
        <ul className="absolute inset-x-0 top-full z-20 mt-1 rounded-xl border border-line bg-white p-1 shadow-xl">
          {Object.keys(MAKES).map(k => (
            <li key={k}>
              <button type="button" aria-pressed={k === value} onClick={() => { change(k); setOpen(false); }}
                className="flex w-full items-center gap-3 rounded-lg px-2.5 py-2 text-left hover:bg-mist aria-pressed:bg-mist">
                {row(k)}{k === value && <Icon name="check" className="size-4 text-good" />}
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
