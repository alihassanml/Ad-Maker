'use client';
import { useEffect, useState } from 'react';
import { STEP_NAMES, type Step } from '@/lib/types';
import Icon from './icons';

const time = (s: number) => (s < 90 ? `${Math.max(1, Math.round(s))} s` : `${Math.floor(s / 60)} min ${Math.round(s % 60)} s`);
// The worker adds steps as it goes. These are shown ahead, so the whole way is visible from the start.
const PIPELINE = ['brand', 'ideas', 'script', 'pictures', 'voice', 'music', 'captions', 'edit'];

function pipeline(steps: Step[], speaks: boolean, captions: boolean): Step[] {
  const soon = (step: string) => ({ step, status: 'waiting', progress: null, started: null, usual: null });
  if (steps.some(s => s.step === 'prompt') && !steps.some(s => s.step === 'image')) return [...steps, soon('image')];
  const making = steps.some(s => s.step === 'start' || s.step === 'brand');          // a new ad, not a small change
  if (!making || steps.some(s => s.step === 'edit')) return steps;
  const reached = Math.max(...steps.map(s => PIPELINE.indexOf(s.step)));
  const ahead = PIPELINE.slice(reached + 1).filter(s => (speaks || s !== 'voice') && ((speaks && captions) || s !== 'captions'));
  return [...steps, ...ahead.map(soon)];
}

/** "3 of 9" from the worker as a part between 0 and 1, if it says one. */
function part(progress: string | null) {
  const m = /(\d+) of (\d+)/.exec(progress ?? '');
  return m ? Number(m[1]) / Math.max(1, Number(m[2])) : null;
}

/** The steps of the ad that is being made now. */
export default function Progress({ steps, workerOn, speaks, captions }: { steps: Step[]; workerOn: boolean; speaks: boolean; captions: boolean }) {
  const [clock, setClock] = useState<number | null>(null);          // only in the browser, so the server HTML matches
  useEffect(() => {
    setClock(Date.now() / 1000);
    const t = setInterval(() => setClock(Date.now() / 1000), 1000);
    return () => clearInterval(t);
  }, []);

  const rows = pipeline(steps, speaks, captions);
  const now = rows.find(s => s.status === 'running') ?? rows.find(s => s.status === 'waiting');
  const done = rows.filter(s => s.status === 'done').length;
  const total = rows.length ? (done + (part(now?.progress ?? null) ?? 0)) / rows.length : 0;

  return (
    <div role="status" className="rounded-2xl border border-line p-5">
      {!workerOn && <p className="mb-3 text-bad">The AI worker is not running. Open the app with start.bat.</p>}
      <div className="flex items-baseline justify-between gap-3">
        <h2>{rows.some(s => s.step === 'image') ? 'Making your picture' : 'Making your ad'}</h2>
        <span className="text-sm tabular-nums text-soft">{done} of {rows.length} steps</span>
      </div>
      <div className="relative mt-3 h-1.5 overflow-hidden rounded-full bg-line">
        <div className="h-full rounded-full bg-good transition-[width] duration-700" style={{ width: `${total * 100}%` }} />
        {workerOn && <div className="absolute inset-y-0 left-0 w-1/4 animate-sweep bg-linear-to-r from-transparent via-white/70 to-transparent" />}
      </div>

      <ol className="mt-5">
        {rows.map((s, i) => {
          const active = s === now, ok = s.status === 'done', share = active ? part(s.progress) : null;
          return (
            <li key={s.step} className="relative flex gap-3 pb-5 last:pb-0">
              {i < rows.length - 1 && <span className={`absolute bottom-0 left-[11px] top-7 w-0.5 ${ok ? 'bg-good' : active ? 'flow-line' : 'bg-line'}`} />}
              <span className={`relative flex size-6 shrink-0 items-center justify-center rounded-full ${ok ? 'bg-good text-white' : active ? 'border-2 border-good' : 'border-2 border-line'}`}>
                {ok && <Icon name="check" className="size-3.5" />}
                {active && <><span className="absolute inset-0 animate-ping rounded-full bg-good/30" /><span className="size-2 animate-pulse rounded-full bg-good" /></>}
              </span>
              <div className="min-w-0 flex-1">
                <div className="flex items-baseline justify-between gap-3">
                  <span className={active ? 'font-semibold' : ok ? '' : 'text-soft'}>{STEP_NAMES[s.step] ?? s.step}{active && s.progress ? `, ${s.progress}` : ''}</span>
                  <span className="shrink-0 text-sm tabular-nums text-soft">
                    {ok ? 'Done' : active && s.started && clock ? time(clock - s.started) : s.usual ? `Usually ${time(s.usual)}` : ''}
                  </span>
                </div>
                {active && (
                  <div className="relative mt-2 h-1 overflow-hidden rounded-full bg-line">
                    {share === null
                      ? <div className="absolute inset-y-0 left-0 w-1/4 animate-sweep rounded-full bg-good" />
                      : <div className="h-full rounded-full bg-good transition-[width] duration-700" style={{ width: `${share * 100}%` }} />}
                  </div>
                )}
              </div>
            </li>
          );
        })}
      </ol>
    </div>
  );
}
