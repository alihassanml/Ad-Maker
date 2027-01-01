'use client';
import { useState } from 'react';
import { MOTIONS, STYLES, type Ad, type Change, type Project, type Shot } from '@/lib/types';

type Draft = Shot & { from: number; again?: boolean };   // from = shot number in the saved ad
const video = (s: Shot) => (s.aiVideo ? s.quality : 'off');

export default function Editor({ ad, project, send }: { ad: Ad; project: Project; send: (c: Change[]) => Promise<boolean> }) {
  const [shots, setShots] = useState<Draft[]>(() => project.shots.map((s, i) => ({ ...s, from: i + 1 })));
  const [end, setEnd] = useState(project.end);
  const [style, setStyle] = useState(project.voice.style);
  const [music, setMusic] = useState({ ...project.music, again: false });
  const [captions, setCaptions] = useState(project.captions);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const base = `/api/ads/${ad.id}`;

  const set = (i: number, part: Partial<Draft>) => setShots(old => old.map((s, k) => (k === i ? { ...s, ...part } : s)));
  const swap = (i: number, j: number) => setShots(old => { const n = [...old]; [n[i], n[j]] = [n[j], n[i]]; return n; });

  /** Only the differences are sent, so everything else stays exactly the same. */
  function changes(): Change[] {
    const out: Change[] = [];
    const add = (op: string, value: string, shot = 0) => out.push({ op, value, shot });
    for (const s of shots) {
      const old = project.shots[s.from - 1];
      if (s.text !== old.text) add('text', s.text, s.from);
      if (s.voice !== old.voice) add('voice', s.voice, s.from);
      if (s.scene !== old.scene) add('picture', s.scene, s.from);
      if (s.again) add('new_picture', '', s.from);
      if (s.file && s.file !== old.file) add('file', s.file, s.from);
      if (s.motion !== old.motion) add('motion', s.motion, s.from);
      if (s.seconds !== old.seconds) add('seconds', String(s.seconds), s.from);
      if (video(s) !== video(old)) add('ai_video', video(s), s.from);
    }
    let order = project.shots.map((_, i) => i + 1);
    for (const n of [...order].reverse()) if (!shots.some(s => s.from === n)) { add('remove', '', order.indexOf(n) + 1); order = order.filter(x => x !== n); }
    shots.forEach((s, k) => {
      const at = order.indexOf(s.from);
      if (at !== k) { add('move', String(k + 1), at + 1); order.splice(k, 0, ...order.splice(at, 1)); }
    });
    if (end.name !== project.end.name) add('name', end.name);
    if (end.line !== project.end.line) add('end_line', end.line);
    if (end.price !== project.end.price) add('price', end.price);
    if (end.button !== project.end.button) add('button', end.button);
    if (style !== project.voice.style) add('voice_style', style);
    if (music.prompt !== project.music.prompt) add('music', music.prompt); else if (music.again) add('music', '');
    if (music.volume !== project.music.volume) add('music_volume', String(music.volume));
    if (music.on !== project.music.on) add('music_on', music.on ? 'yes' : 'no');
    if (captions !== project.captions) add('captions', captions ? 'yes' : 'no');
    return out;
  }

  async function upload(i: number, file: File | undefined) {
    if (!file) return;
    setError(''); setBusy(true);
    const form = new FormData();
    form.set('file', file);
    const r = await fetch(`${base}/upload`, { method: 'POST', body: form }).catch(() => null);
    const data = await r?.json().catch(() => null);
    if (r?.ok) set(i, { file: data.name, picture: data.name, again: false }); else setError(data?.error ?? 'The file could not be saved.');
    setBusy(false);
  }

  const list = changes();
  const clips = shots.filter(s => s.kind === 'scene' && s.aiVideo).length;
  const allClips = (value: 'off' | 'fast' | 'final') => setShots(old => old.map(s => (s.kind === 'scene' ? { ...s, aiVideo: value !== 'off', quality: value === 'off' ? s.quality : value } : s)));

  return (
    <section className="border-t border-line pt-6" aria-labelledby="edit">
      <div className="flex flex-wrap items-baseline justify-between gap-x-4"><h2 id="edit" className="text-xl">Edit the ad</h2><span className="text-sm text-soft">Only the parts you change are made again</span></div>
      <ol>
        {shots.map((s, i) => (
          <li key={s.id} className="grid grid-cols-[5rem_minmax(0,1fr)] gap-4 border-b border-line py-6 sm:grid-cols-[7rem_minmax(0,1fr)] sm:gap-5">
            <div className="grid aspect-9/16 place-items-center self-start overflow-hidden rounded-lg bg-mist text-center text-sm text-soft">
              {s.picture ? (/\.(mp4|mov|webm)$/.test(s.picture) ? <video src={`${base}/${s.picture}`} muted className="size-full object-cover" /> : <img src={`${base}/${s.picture}`} alt="" loading="lazy" className="size-full object-cover" />) : <span>{s.kind === 'end' ? 'End card' : 'No picture'}</span>}
            </div>
            <div className="min-w-0">
              <h3>{s.kind === 'end' ? 'End card' : `Shot ${i + 1}`}{s.kind === 'photo' && !s.file ? ', your real product photo' : ''}</h3>
              <label className="field">Voice<textarea rows={2} dir="auto" value={s.voice} maxLength={300} onChange={e => set(i, { voice: e.target.value })} /></label>
              {s.kind === 'end' ? (
                <div className="grid grid-cols-2 gap-x-4">
                  {([['name', 'Name'], ['line', 'Last line'], ['price', 'Price'], ['button', 'Button']] as const).map(([k, label]) => (
                    <label className="field" key={k}>{label}<input type="text" dir="auto" maxLength={80} value={end[k]} onChange={e => setEnd({ ...end, [k]: e.target.value })} /></label>
                  ))}
                </div>
              ) : (
                <>
                  {s.kind === 'scene' && !s.file && <label className="field">Picture, in English<textarea rows={6} value={s.scene} maxLength={1500} onChange={e => set(i, { scene: e.target.value })} /></label>}
                  <div className="grid grid-cols-2 gap-x-4">
                    <label className="field">Words on screen<input type="text" dir="auto" maxLength={80} value={s.text} onChange={e => set(i, { text: e.target.value })} /></label>
                    <label className="field">Camera<select value={s.motion} onChange={e => set(i, { motion: e.target.value })}>{Object.entries(MOTIONS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select></label>
                    <label className="field">Shortest length<select value={s.seconds} onChange={e => set(i, { seconds: Number(e.target.value) })}>
                      {[...new Set([0, 1, 1.5, 2, 3, 4, 5, 6, 8, s.seconds])].sort((a, b) => a - b).map(n => <option key={n} value={n}>{n ? `${n} seconds` : 'Automatic'}</option>)}</select></label>
                    {s.kind === 'scene' && <label className="field">Movement<select value={video(s)} onChange={e => set(i, { aiVideo: e.target.value !== 'off', quality: e.target.value === 'final' ? 'final' : 'fast' })}>
                      <option value="off">Moving picture, fast</option><option value="fast">AI video draft, slow</option><option value="final">AI video final, slowest</option></select></label>}
                  </div>
                </>
              )}
              <div className="mt-4 flex flex-wrap items-center gap-2">
                {s.kind === 'scene' && !s.file && <button type="button" className="btn-quiet" aria-pressed={!!s.again} onClick={() => set(i, { again: !s.again })}>{s.again ? 'New picture, on save' : 'New picture'}</button>}
                <label className="btn-quiet relative cursor-pointer has-focus-visible:outline-2 has-focus-visible:outline-good">Use my own file<input type="file" className="absolute inset-0 opacity-0" disabled={busy} accept="image/jpeg,image/png,image/webp,video/mp4,video/quicktime,video/webm" onChange={e => { void upload(i, e.target.files?.[0]); e.target.value = ''; }} /></label>
                {s.kind !== 'end' && <>
                  <button type="button" className="btn-quiet" disabled={i === 0} onClick={() => swap(i, i - 1)}>Move up</button>
                  <button type="button" className="btn-quiet" disabled={i >= shots.length - 2} onClick={() => swap(i, i + 1)}>Move down</button>
                  <button type="button" className="btn-quiet" disabled={shots.length <= 2} onClick={() => setShots(shots.filter((_, k) => k !== i))}>Remove</button>
                </>}
              </div>
            </div>
          </li>
        ))}
      </ol>
      <h2 className="mt-8 text-xl">Sound and captions</h2>
      <div className="grid grid-cols-2 gap-x-4">
        <label className="field col-span-2">Music, in English<input type="text" value={music.prompt} maxLength={300} onChange={e => setMusic({ ...music, prompt: e.target.value })} /></label>
        <label className="field">Music volume<select value={music.volume} onChange={e => setMusic({ ...music, volume: Number(e.target.value) })}>
          {[...new Set([-26, -20, -14, -10, -6, music.volume])].sort((a, b) => a - b).map(v => <option key={v} value={v}>{({ '-26': 'Very quiet', '-20': 'Quiet', '-14': 'Normal', '-10': 'Loud', '-6': 'Very loud' } as Record<string, string>)[v] ?? `${v} dB`}</option>)}</select></label>
        {project.voice.engine === 'libra' && <label className="field">Voice style<select value={style} onChange={e => setStyle(e.target.value)}>{STYLES.map(v => <option key={v} value={v}>{v[0].toUpperCase() + v.slice(1)}</option>)}</select></label>}
      </div>
      <div className="mt-3 flex flex-wrap items-center gap-x-6">
        <label className="flex min-h-11 items-center gap-2 *:size-5 *:accent-good"><input type="checkbox" checked={music.on} onChange={e => setMusic({ ...music, on: e.target.checked })} />Music</label>
        <label className="flex min-h-11 items-center gap-2 *:size-5 *:accent-good"><input type="checkbox" checked={music.again} onChange={e => setMusic({ ...music, again: e.target.checked })} />Make new music</label>
        <label className="flex min-h-11 items-center gap-2 *:size-5 *:accent-good"><input type="checkbox" checked={captions} onChange={e => setCaptions(e.target.checked)} />Captions</label>
      </div>
      <h2 className="mt-8 text-xl">AI video for all scenes</h2>
      <p className="note">Wan films every scene. This is slow. Your real product photo is never changed by it.</p>
      <div className="mt-3 flex flex-wrap items-center gap-2">
        <button type="button" className="btn-quiet" onClick={() => allClips('fast')}>Draft, slow</button>
        <button type="button" className="btn-quiet" onClick={() => allClips('final')}>Final, slowest</button>
        <button type="button" className="btn-quiet" onClick={() => allClips('off')}>Off</button>
      </div>
      <div className="sticky bottom-0 mt-8 flex items-center justify-between gap-4 border-t border-line bg-white py-3">
        <p role="status">{error ? <span className="text-bad">{error}</span> : list.length ? `${list.length} ${list.length === 1 ? 'change' : 'changes'} not saved${clips ? `. ${clips} AI video ${clips === 1 ? 'clip' : 'clips'}, this can take a long time` : ''}` : 'No changes'}</p>
        <button type="button" className="btn shrink-0" disabled={busy || !list.length} onClick={async () => { setBusy(true); if (!await send(list)) setBusy(false); }}>Save and update video</button>
      </div>
    </section>
  );
}
