'use client';
import { useEffect, useRef, useState, type KeyboardEvent, type ReactNode } from 'react';
import { IMAGE_SIZES, MAKES, QUALITIES, WRITERS } from '@/lib/types';
import History from './history';
import Icon from './icons';
import type { Prefs } from './prefs';
import TopBar from './top-bar';

export function usePanel() {
  const [mode, setMode] = useState<'auto' | 'open' | 'closed'>('auto');      // auto: open on a wide screen
  const shown = () => (mode === 'auto' ? window.matchMedia('(min-width: 1100px)').matches : mode === 'open');
  return { mode, toggle: () => setMode(shown() ? 'closed' : 'open'), open: () => setMode('open'), close: () => setMode('closed') };
}
export type Panel = ReturnType<typeof usePanel>;

export const modelLabel = (prefs: Prefs, speaks = prefs.speak, music = prefs.music) =>
  `${prefs.make === 'auto' ? '' : `${MAKES[prefs.make].name}, `}${prefs.make === 'image' && prefs.imageSize !== 'auto' ? `${IMAGE_SIZES[prefs.imageSize]}, ` : ''}${prefs.make === 'image' && prefs.imageQuality !== 'standard' ? `${QUALITIES[prefs.imageQuality]} quality, ` : ''}${WRITERS[prefs.writer].split(',')[0]}${prefs.reasoning ? ', reasoning on' : ''}`
  + (prefs.make === 'image' ? '' : `${speaks ? '' : ', no voice'}${music ? '' : ', no music'}`);

export const sendOnEnter = (e: KeyboardEvent<HTMLTextAreaElement>) => {
  if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) { e.preventDefault(); e.currentTarget.form?.requestSubmit(); }
};

const SHOWN = { auto: 'hidden min-[1100px]:block', open: 'block', closed: 'hidden' };

type Props = { title: string; actions?: ReactNode; panel: Panel; models: ReactNode; composer?: ReactNode; follow?: string; children: ReactNode };

/** Messages in the middle, the input below them, the models on the right. */
export default function ChatShell({ title, actions, panel, models, composer, follow, children }: Props) {
  const thread = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (follow) thread.current?.scrollTo({ top: thread.current.scrollHeight, behavior: 'smooth' });
  }, [follow]);

  return (
    <main className="flex min-h-0 min-w-0">
      <section className="flex min-w-0 flex-1 flex-col">
        <TopBar title={title}>
          <History />
          {actions}
          <button type="button" className="btn-bar" aria-label="Models" aria-controls="models" onClick={panel.toggle}>
            <Icon name="settings" className="size-4" /><span className="max-sm:hidden">Models</span>
          </button>
        </TopBar>
        <div ref={thread} className="min-h-0 flex-1 overflow-y-auto [scrollbar-gutter:stable_both-edges]">{children}</div>
        {composer && <div className="column pb-5 pt-4">{composer}</div>}
      </section>
      <aside id="models" aria-label="Models"
        className={`w-80 shrink-0 overflow-y-auto border-l border-line bg-mist px-5 pb-8 pt-3 max-[1099px]:fixed max-[1099px]:inset-y-0 max-[1099px]:right-0 max-[1099px]:z-10 max-[1099px]:max-w-full max-[1099px]:shadow-2xl ${SHOWN[panel.mode]}`}>
        {models}
      </aside>
    </main>
  );
}
