'use client';
import Link from 'next/link';
import { Fragment, useCallback, useEffect, useRef, useState, type FormEvent, type ReactNode } from 'react';
import { LANGUAGES, type Change, type Thread } from '@/lib/types';
import CopyButton from '../../copy-button';
import ChatShell, { modelLabel, sendOnEnter, usePanel } from '../../chat-shell';
import Icon from '../../icons';
import ModelPanel from '../../model-panel';
import { usePrefs } from '../../prefs';
import Progress from '../../progress';
import Viewer, { type Shown } from '../../viewer';
import Editor from './editor';

/** The user's own message. A long one shows its first lines until "Show more". Copy always takes all of it. */
function You({ text, children }: { text: string; children: ReactNode }) {
  const [open, setOpen] = useState(false);
  const long = text.length > 400 || text.split('\n').length > 7;
  return (
    <div className="flex max-w-[85%] flex-col items-end gap-1 self-end">
      <div className="max-w-full whitespace-pre-wrap rounded-2xl rounded-br-sm bg-mist px-4 py-3 wrap-anywhere">
        <div className={long && !open ? 'relative max-h-36 overflow-hidden' : ''}>
          {children}
          {long && !open && <span aria-hidden="true" className="absolute inset-x-0 bottom-0 h-12 bg-linear-to-t from-mist" />}
        </div>
        {long && <button type="button" aria-expanded={open} onClick={() => setOpen(!open)} className="mt-2 text-sm font-semibold underline-offset-4 hover:underline">{open ? 'Show less' : 'Show more'}</button>}
      </div>
      <CopyButton text={text} />
    </div>
  );
}

const Typing = () => (
  <p role="status" aria-label="Working on it" className="flex gap-1.5 py-2">
    {[0, 150, 300].map(d => <span key={d} className="size-2 animate-bounce rounded-full bg-soft" style={{ animationDelay: `${d}ms` }} />)}
  </p>
);

export default function AdChat({ first }: { first: Thread }) {
  const [{ ad, turns, workerOn, inLine }, setData] = useState(first);
  const [say, setSay] = useState('');
  const [error, setError] = useState('');
  const line = useRef(Promise.resolve());             // messages go out one after the other
  const [editing, setEditing] = useState(false);
  const [shown, setShown] = useState<Shown | null>(null);
  const editor = useRef<HTMLDivElement>(null);
  const panel = usePanel();
  const [prefs, set] = usePrefs();
  const making = ad.status === 'making';
  const base = `/api/ads/${ad.id}`;

  const load = useCallback(async () => {
    const r = await fetch(base).catch(() => null);
    if (r?.ok) setData(await r.json());
  }, [base]);

  useEffect(() => {
    if (!making) return;
    const t = setInterval(load, 1500);
    return () => clearInterval(t);
  }, [making, load]);

  useEffect(() => { if (editing) editor.current?.scrollIntoView({ block: 'start', behavior: 'smooth' }); }, [editing]);

  async function send(body: { changes?: Change[]; say?: string; action?: string }) {
    setError('');
    const r = await fetch(`${base}/change`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ ...body, writer: prefs.writer, reasoning: prefs.reasoning, make: prefs.make, imageSize: prefs.imageSize, imageQuality: prefs.imageQuality }) }).catch(() => null);
    if (!r?.ok) { setError(r ? (await r.json().catch(() => ({}))).error ?? 'Something went wrong.' : 'The app is not answering. Is it still running?'); return false; }
    setEditing(false);
    await load();
    return true;
  }

  function chat(e: FormEvent) {
    e.preventDefault();
    const text = say.trim();
    if (!canWrite || !text) return;
    setSay('');
    // In the order they were written. One that could not be sent comes back into the box, so none is lost.
    line.current = line.current.then(async () => {
      if (!(await send({ say: text }))) setSay(now => (now ? `${text}\n${now}` : text));
    });
  }

  const useVoice = (model: string, speaker: string) => void send({ changes: [{ op: 'voice_model', value: speaker ? `${model}:${speaker}` : model }] });
  const setSpeaks = (on: boolean) => void send({ changes: [{ op: 'voice_on', value: on ? 'yes' : 'no' }] });
  const speaks = ad.project ? ad.project.voice.on !== false : ad.voiceOn !== false;
  const music = ad.project ? ad.project.music.on : ad.musicOn !== false;
  const setMusic = (on: boolean) => void send({ changes: [{ op: 'music_on', value: on ? 'yes' : 'no' }] });
  const captions = ad.project ? ad.project.captions : ad.captionsOn !== false;
  const aiLabel = ad.project ? !!ad.project.label : !!ad.aiLabel;
  const setCaptions = (on: boolean) => void send({ changes: [{ op: 'captions', value: on ? 'yes' : 'no' }] });
  const setAiLabel = (on: boolean) => void send({ changes: [{ op: 'ai_label', value: on ? 'yes' : 'no' }] });
  const mood = ad.project?.voice.style && ad.project.voice.engine === 'libra' ? ad.project.voice.style : ad.mood || 'cheerful';
  const setMood = (value: string) => void send({ changes: [{ op: 'voice_style', value }] });
  const talk = !!ad.chat && !ad.started;                        // only a conversation so far
  const pictures = ad.kind === 'image';
  const drawing = ad.steps.some(s => s.step === 'prompt' || s.step === 'image');
  const canWrite = !!ad.project || talk || pictures || making;
  const language = ad.language ?? ad.project?.language ?? 'en';
  const details = ad.details ?? '';

  return (
    <ChatShell title={ad.title} panel={panel} follow={`${turns.length} ${turns.at(-1)?.state} ${turns.at(-1)?.image} ${ad.status} ${ad.video}`}
      actions={<Link href="/" className="btn-bar btn-bar-main" aria-label="New ad"><Icon name="plus" className="size-4" /><span className="max-sm:hidden">New ad</span></Link>}
      models={<ModelPanel prefs={prefs} set={set} language={language} close={panel.close} ad={{ voice: ad.project?.voice ?? null, music, captions, aiLabel, mood, setMood, busy: making, useVoice, setSpeaks, setMusic, setCaptions, setAiLabel, pictures }} />}
      composer={
        <form onSubmit={chat} className="rounded-3xl border border-line bg-white p-2 shadow-lg shadow-ink/5 focus-within:border-ink">
          <textarea value={say} onChange={e => setSay(e.target.value)} onKeyDown={sendOnEnter} rows={1} maxLength={6000} dir="auto"
            disabled={!canWrite} aria-label="Message"
            placeholder={making ? 'Write your next message, it waits in line' : talk ? 'Describe your ad or picture' : pictures ? 'Describe a change or a new picture' : canWrite ? 'Tell me what to change' : 'Press Try again to finish this ad'}
            className="field-sizing-content block max-h-40 w-full resize-none bg-transparent px-3 py-2 outline-none placeholder:text-soft" />
          <div className="flex items-center gap-2">
            <button type="button" className="btn-quiet min-w-0 rounded-full" aria-controls="models" onClick={panel.open}><span className="truncate">{modelLabel(prefs, speaks, music)}</span></button>
            {/* One button: it sends. While something is being made and the box is empty, it stops it. */}
            {making && !say.trim() ? (
              <button key="stop" type="button" aria-label="Stop" title="Stop" onClick={() => send({ action: 'cancel' })} className="btn-icon ml-auto bg-ink text-white">
                <Icon name="stop" />
              </button>
            ) : (
              <button key="send" aria-label="Send" title="Send" disabled={!canWrite || !say.trim()} className="btn-icon ml-auto bg-ink text-white disabled:cursor-default disabled:bg-line">
                <Icon name="send" />
              </button>
            )}
          </div>
        </form>
      }>
      <div className="column flex flex-col gap-6 py-6">
        {!ad.chat && <You text={[details.includes(ad.input) ? '' : ad.input, details].filter(Boolean).join('\n')}>
          {!details.includes(ad.input) && <p dir="auto">{ad.input}</p>}
          {details && <p dir="auto">{details}</p>}
          {ad.photo && <img src={`${base}/${ad.photo}`} alt="Your product photo" className="my-2 max-h-40 max-w-32 rounded-lg" />}
          <p className="mt-1 text-sm text-soft">{LANGUAGES[language]}{ad.seconds ? `, about ${ad.seconds} seconds` : ''}</p>
        </You>}

        {turns.map((t, i) => (
          <Fragment key={t.run}>
            <You text={t.say}>
              <p dir="auto">{t.say}</p>
              {i === 0 && ad.chat && ad.photo && <img src={`${base}/${ad.photo}`} alt="Your product photo" className="my-2 max-h-40 max-w-32 rounded-lg" />}
            </You>
            <div className="wrap-anywhere">
              {t.state === 'queued' ? <p className="text-sm text-soft">In line. It is answered after the one before.</p>
                : t.drawing ? (
                  <>
                    {t.reply && <p dir="auto">{t.reply}</p>}
                    {t.deleted ? <p className="mt-2 text-sm text-soft">This picture was deleted.</p> : t.image ? (
                      <div className="mt-3">
                        <button type="button" title="Open" aria-label="Open picture" onClick={() => setShown({ title: ad.title, src: `${base}/${t.image}` })} className="block cursor-zoom-in overflow-hidden rounded-2xl">
                          <img src={`${base}/${t.image}`} alt={t.say} className="max-h-[min(62vh,600px)] max-w-full" />
                        </button>
                        <a className="btn-tool mt-1" title="Download" aria-label="Download" href={`${base}/${t.image}?download`}><Icon name="download" /></a>
                      </div>
                    ) : t.state === 'making' ? (
                      <div className="mt-3 flex flex-col items-start gap-5 md:flex-row">
                        <div aria-hidden="true" className="skeleton aspect-9/16 w-44 shrink-0 animate-pulse rounded-2xl" />
                        <div className="w-full min-w-0 flex-1"><Progress steps={ad.steps} workerOn={workerOn} speaks={speaks} captions={captions} /></div>
                      </div>
                    ) : null}
                    {t.error && <p className="mt-2 text-bad">{t.error}</p>}
                  </>
                )
                : t.state === 'making' ? <Typing /> : t.error ? <p className="text-bad">{t.error}</p> : <p dir="auto">{t.reply || 'Done.'}</p>}
            </div>
          </Fragment>
        ))}

        <div className="wrap-anywhere">
          {ad.sample && <p className="note mb-3">This is an old sample, made without AI models.</p>}
          {ad.note && <p className="note mb-3">{ad.note}</p>}
          {ad.status === 'failed' && ad.error !== turns.at(-1)?.error && <p className="mb-3 text-bad" role="alert">{ad.error}</p>}

          {inLine && <p role="status" className="mb-3 text-sm text-soft">Waiting in line: another ad is using the GPU. Yours starts after its current step.</p>}
          {((making && !talk && !pictures && !drawing) || ad.video) && (
            <div className="flex flex-col items-start gap-5 md:flex-row">
              {ad.video
                ? <video key={ad.video} src={`${base}/${ad.video}`} poster={ad.cover ? `${base}/${ad.cover}` : undefined} controls playsInline
                    className={`aspect-9/16 max-w-full rounded-2xl bg-ink ${making ? 'w-44 shrink-0' : 'h-[min(62vh,600px)]'}`} />
                : (
                  <div aria-hidden="true" className="skeleton flex aspect-9/16 w-44 shrink-0 flex-col justify-end gap-2 rounded-2xl p-4">
                    <span className="h-3 w-full animate-pulse rounded-full bg-line" />
                    <span className="h-3 w-2/3 animate-pulse rounded-full bg-line" />
                  </div>
                )}
              {making && !talk && !drawing && <div className="w-full min-w-0 flex-1"><Progress steps={ad.steps} workerOn={workerOn} speaks={speaks} captions={captions} /></div>}
            </div>
          )}

          <div className="mt-4 flex flex-wrap items-center gap-2">
            {ad.video && <a className="btn-tool" title="Download" aria-label="Download" href={`${base}/${ad.video}?download`}><Icon name="download" /></a>}
            {ad.project && !making && <button type="button" className="btn-tool" title={editing ? 'Close editor' : 'Edit shots'} aria-label="Edit shots" aria-expanded={editing} onClick={() => setEditing(!editing)}><Icon name="edit" /></button>}
            {!making && ad.sample && <button className="btn-quiet" onClick={() => send({ action: 'start' })}>Make it with AI</button>}
            {ad.status === 'failed' && !ad.sample && !pictures && <button className="btn-quiet" onClick={() => send({ action: 'start' })}>Try again</button>}
            {!making && ((ad.version ?? 0) > 1 || (ad.status === 'failed' && !!ad.version)) && <button type="button" className="btn-tool" title="Undo" aria-label="Undo" onClick={() => send({ changes: [{ op: 'undo' }] })}><Icon name="undo" /></button>}
            {!making && (ad.ideas?.length ?? 0) > 1 && <button type="button" className="btn-tool" title="Try another idea" aria-label="Try another idea" onClick={() => send({ changes: [{ op: 'other_idea' }] })}><Icon name="shuffle" /></button>}
          </div>
          {error && <p className="note text-bad" role="alert">{error}</p>}
        </div>

        {editing && ad.project && !making && (
          <div ref={editor}><Editor key={`${ad.version}-${ad.video}-${ad.steps.length}-${ad.status}`} ad={ad} project={ad.project} send={changes => send({ changes })} /></div>
        )}
      </div>
      <Viewer shown={shown} close={() => setShown(null)} />
    </ChatShell>
  );
}
