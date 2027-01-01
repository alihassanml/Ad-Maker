'use client';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useEffect, useState, type FormEvent } from 'react';
import { LANGUAGES, voiceFor } from '@/lib/types';
import ChatShell, { modelLabel, sendOnEnter, usePanel } from './chat-shell';
import Icon from './icons';
import ModelPanel from './model-panel';
import { usePrefs } from './prefs';

export default function NewChat({ workerOnAtStart, activeAtStart }: { workerOnAtStart: boolean; activeAtStart: string | null }) {
  const router = useRouter();
  const panel = usePanel();
  const [prefs, set] = usePrefs();
  const [prompt, setPrompt] = useState('');
  const [language, setLanguage] = useState('en');
  const [seconds, setSeconds] = useState('20');
  const [photo, setPhoto] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [workerOn, setWorkerOn] = useState(workerOnAtStart);
  const [active, setActive] = useState(activeAtStart);

  useEffect(() => {
    if (!photo) { setPreview(null); return; }
    const url = URL.createObjectURL(photo);
    setPreview(url);
    return () => URL.revokeObjectURL(url);
  }, [photo]);

  useEffect(() => {
    const t = setInterval(async () => {
      const r = await fetch('/api/ads').catch(() => null);
      if (!r?.ok) return;
      const data = await r.json();
      setWorkerOn(data.workerOn);
      setActive(data.active);
    }, 3000);
    return () => clearInterval(t);
  }, []);

  const still = prefs.make === 'image';

  async function create(e: FormEvent) {
    e.preventDefault();
    if (busy || !prompt.trim()) return;
    const voice = voiceFor(language, prefs.voiceModel, prefs.speaker);
    const form = new FormData();
    for (const [k, v] of Object.entries({ prompt, language, seconds, writer: prefs.writer, reasoning: prefs.reasoning ? 'on' : '', voiceModel: voice.engine, voice: voice.speaker, voiceOn: prefs.speak ? 'on' : 'off', musicOn: prefs.music ? 'on' : 'off', captionsOn: prefs.captions ? 'on' : 'off', aiLabel: prefs.aiLabel ? 'on' : 'off', mood: prefs.mood, make: prefs.make, imageSize: prefs.imageSize, imageQuality: prefs.imageQuality })) form.set(k, v);
    if (photo && !still) form.set('photo', photo);
    setBusy(true); setError('');
    try {
      const r = await fetch('/api/ads', { method: 'POST', body: form });
      const data = await r.json();
      if (!r.ok) throw new Error(data.error);
      router.push(`/ad/${data.id}`);
    } catch (err) {
      setError(err instanceof TypeError ? 'The app is not answering. Is it still running?' : err instanceof Error ? err.message : 'Something went wrong.');
      setBusy(false);
    }
  }

  const video = (
    <>
      <label className="field">Language
        <select value={language} onChange={e => setLanguage(e.target.value)}>{Object.entries(LANGUAGES).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select>
      </label>
      <label className="field">Length
        <select value={seconds} onChange={e => setSeconds(e.target.value)}>
          <option value="15">About 15 seconds</option><option value="20">About 20 seconds</option><option value="30">About 30 seconds</option>
        </select>
      </label>
    </>
  );

  return (
    <ChatShell title="New ad" panel={panel} models={<ModelPanel prefs={prefs} set={set} language={language} close={panel.close} video={video} />}>
      <div className="column flex min-h-full flex-col justify-center py-8">
        {active && (
          <p role="status" className="mx-auto mb-6 flex items-center gap-3 rounded-full bg-mist py-2 pl-4 pr-2 text-sm">
            <span className="size-2 animate-pulse rounded-full bg-good" />An ad is being made
            <Link href={`/ad/${active}`} className="btn-quiet min-h-8 rounded-full bg-white">Show it</Link>
          </p>
        )}
        <h2 className="text-center text-3xl">{still ? 'What should the picture show?' : 'What are we advertising?'}</h2>
        <p className="mb-8 mt-3 text-center text-soft">Write one message. You get {still ? 'a picture' : prefs.make === 'video' ? 'a vertical video ad' : 'a video ad or a picture'}, made on this PC.</p>

        <form onSubmit={create} className="rounded-3xl border border-line bg-white p-2 shadow-lg shadow-ink/5 focus-within:border-ink">
          {preview && !still && (
            <div className="relative mx-2 mt-2 inline-block">
              <img src={preview} alt={photo!.name} className="size-16 rounded-xl object-cover" />
              <button type="button" aria-label="Remove photo" onClick={() => setPhoto(null)} className="absolute -right-2 -top-2 flex size-6 items-center justify-center rounded-full bg-ink text-white"><Icon name="close" className="size-3.5" /></button>
            </div>
          )}
          <textarea value={prompt} onChange={e => setPrompt(e.target.value)} onKeyDown={sendOnEnter} rows={3} maxLength={6000} dir="auto" autoFocus readOnly={busy}
            aria-label="Message" placeholder={still ? 'Describe the picture you want' : 'Describe your ad: brand or website, what you sell, the price, and who it is for'}
            className="field-sizing-content block max-h-60 w-full resize-none bg-transparent px-3 py-2 outline-none placeholder:text-soft" />
          <div className="flex items-center gap-2">
            {!still && <label title="Add product photo" className="btn-icon relative cursor-pointer hover:bg-mist has-focus-visible:outline-2 has-focus-visible:outline-good">
              <Icon name="attach" />
              <input type="file" aria-label="Add product photo" accept="image/jpeg,image/png,image/webp" className="absolute inset-0 cursor-pointer opacity-0"
                onChange={e => { setPhoto(e.target.files?.[0] ?? null); e.target.value = ''; }} />
            </label>}
            <button type="button" className="btn-quiet min-w-0 rounded-full" aria-controls="models" onClick={panel.open}>
              <span className="truncate">{modelLabel(prefs)}{still ? '' : `, ${LANGUAGES[language]}, ${seconds} s`}</span>
            </button>
            <button aria-label="Send" title="Send" disabled={busy || !prompt.trim()} className="btn-icon ml-auto bg-ink text-white disabled:cursor-default disabled:bg-line">
              {busy ? <span className="size-4 animate-spin rounded-full border-2 border-white border-t-transparent" /> : <Icon name="send" />}
            </button>
          </div>
        </form>
        {!still && <p className="note text-center">Only facts you write here or on the website are used in the ad.</p>}
        {error && <p className="note text-center text-bad" role="alert">{error}</p>}
        {!workerOn && <p className="note text-center text-bad">The AI worker is not running. Open the app with start.bat.</p>}
      </div>
    </ChatShell>
  );
}
