'use client';
import { useEffect, useRef, type ReactNode } from 'react';
import Icon from './icons';

export type Shown = { title: string; src: string; video?: boolean; poster?: string };

/** One picture or video over the whole window, with download and close. Escape or a click beside it closes it. */
export default function Viewer({ shown, close, actions }: { shown: Shown | null; close: () => void; actions?: ReactNode }) {
  const dialog = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const d = dialog.current!;
    if (shown && !d.open) d.showModal();
    else if (!shown && d.open) d.close();
  }, [shown]);

  const tool = 'inline-flex h-10 items-center gap-2 rounded-lg px-3 text-sm font-semibold text-white no-underline hover:bg-white/15';
  return (
    <dialog ref={dialog} aria-label={shown?.title} onClose={close}
      className="m-0 size-full max-h-none max-w-none bg-ink/95 p-0 text-base text-white backdrop:bg-ink/60">
      {shown && (
        <div className="flex size-full flex-col">
          <div className="flex shrink-0 items-center gap-1 px-4 py-3">
            <p dir="auto" className="min-w-0 flex-1 truncate font-semibold">{shown.title}</p>
            {actions}
            <a className={tool} href={`${shown.src}?download`}><Icon name="download" /><span className="max-sm:hidden">Download</span></a>
            <button type="button" className={tool} onClick={close} aria-label="Close"><Icon name="close" /></button>
          </div>
          <div className="flex min-h-0 flex-1 items-center justify-center p-4 pt-0" onClick={e => { if (e.target === e.currentTarget) close(); }}>
            {shown.video
              ? <video key={shown.src} src={shown.src} poster={shown.poster} controls autoPlay playsInline className="aspect-9/16 h-full max-w-full rounded-xl bg-ink" />
              : <img src={shown.src} alt={shown.title} className="max-h-full max-w-full rounded-xl object-contain" />}
          </div>
        </div>
      )}
    </dialog>
  );
}
