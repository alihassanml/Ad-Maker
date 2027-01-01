'use client';
import { useEffect, useState, type ReactNode } from 'react';
import { IMAGE_SIZES, LANGUAGES, MOOD_ENGINES, MOODS, PIXELS, QUALITIES, VOICE_MODELS, voiceFor, WRITERS } from '@/lib/types';
import Icon from './icons';
import MakeMenu from './make-menu';
import type { Prefs } from './prefs';

const NOTES: Record<string, string> = { '9b': 'Default', '4b': 'Uses less GPU memory' };
const FIXED = [['Pictures', 'Z-Image Turbo'], ['AI video', 'Wan 2.2 5B'], ['Music', 'Stable Audio Open'], ['Captions', 'Whisper']];

type Props = {
  prefs: Prefs; set: (part: Partial<Prefs>) => void; language: string; close: () => void;
  /** Language and length, on the screen of a new ad. */
  video?: ReactNode;
  /** Set on the screen of an ad: its voice now (null before the script is written), and how to change it. */
  ad?: {
    voice: { engine: string; name: string; on?: boolean } | null; music: boolean; captions: boolean; aiLabel: boolean; mood: string; busy: boolean;
    setMood: (mood: string) => void;
    /** This chat makes pictures, so there is no sound or screen text to set. */
    pictures: boolean;
    setCaptions: (on: boolean) => void; setAiLabel: (on: boolean) => void;
    useVoice: (model: string, speaker: string) => void; setSpeaks: (on: boolean) => void; setMusic: (on: boolean) => void;
  };
};

const Switch = ({ name, note, on, change }: { name: string; note: string; on: boolean; change: (on: boolean) => void }) => (
  <label className="mb-2 flex min-h-12 cursor-pointer items-center gap-3 rounded-xl border border-line bg-white px-3 py-2.5">
    <span className="flex-1">{name}<span className="block text-sm text-soft">{note}</span></span>
    <input type="checkbox" role="switch" className={SWITCH} checked={on} onChange={e => change(e.target.checked)} />
  </label>
);

const title = (s: string) => s[0].toUpperCase() + s.slice(1);
const SWITCH = 'relative h-6 w-10 shrink-0 appearance-none rounded-full bg-soft/40 transition-colors after:absolute after:left-0.5 after:top-0.5 after:size-5 after:rounded-full after:bg-white after:transition-transform checked:bg-good checked:after:translate-x-4';
const CHOICE = 'mb-2 flex min-h-12 cursor-pointer items-center gap-3 rounded-xl border border-line bg-white px-3 py-2.5 has-checked:border-good has-checked:ring-1 has-checked:ring-good has-disabled:cursor-default has-disabled:opacity-50';

export default function ModelPanel({ prefs, set, language, close, video, ad }: Props) {
  const now = ad?.voice;
  const [draft, setDraft] = useState({ engine: now?.engine ?? '', speaker: now?.name ?? '' });
  useEffect(() => setDraft({ engine: now?.engine ?? '', speaker: now?.name ?? '' }), [now?.engine, now?.name]);

  // A new ad takes the saved choice. An existing ad shows its own voice until the user changes it.
  const voice = now ? draft : voiceFor(language, prefs.voiceModel, prefs.speaker);
  const pick = (engine: string, speaker = '') => {
    const next = voiceFor(language, engine, speaker);
    if (now) setDraft(next); else set({ voiceModel: next.engine, speaker: next.speaker });
  };
  const speakers = VOICE_MODELS[voice.engine]?.speakers ?? [];
  const changed = !!now && (voice.engine !== now.engine || voice.speaker !== now.name);
  const speaks = now ? now.on !== false : prefs.speak;
  const music = now ? ad!.music : prefs.music;
  const captions = now ? ad!.captions : prefs.captions;
  const aiLabel = now ? ad!.aiLabel : prefs.aiLabel;
  const mood = now ? ad!.mood : prefs.mood;
  const still = ad ? ad.pictures : prefs.make === 'image';

  return (
    <>
      <div className="flex min-h-10 items-center justify-between">
        <h2 className="text-xl">Models</h2>
        <button type="button" className="btn-icon hover:bg-line" aria-label="Close" onClick={close}><Icon name="close" /></button>
      </div>

      <h3 className="mb-2 mt-4">Make</h3>
      <MakeMenu value={prefs.make} change={make => set({ make })} />

      {prefs.make !== 'video' && (
        <fieldset className="mt-6">
          <legend className="font-semibold">Picture</legend>
          <label className="field">Size
            <select value={prefs.imageSize} onChange={e => set({ imageSize: e.target.value })}>{Object.entries(IMAGE_SIZES).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select>
          </label>
          <label className="field">Quality
            <select value={prefs.imageQuality} onChange={e => set({ imageQuality: e.target.value })}>{Object.entries(QUALITIES).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select>
          </label>
          <p className="note">{prefs.imageSize === 'auto' ? `Tall is ${PIXELS[prefs.imageQuality].tall} pixels.` : `${PIXELS[prefs.imageQuality][prefs.imageSize]} pixels.`}{prefs.imageQuality === 'high' ? ' High is slower.' : ''}</p>
        </fieldset>
      )}

      <fieldset className="mt-6">
        <legend className="mb-2 font-semibold">Writer</legend>
        {Object.entries(WRITERS).map(([k, name]) => (
          <label className={CHOICE} key={k}>
            <input type="radio" name="writer" className="size-4 accent-good" checked={prefs.writer === k} onChange={() => set({ writer: k })} />
            <span>{name.split(',')[0]}<span className="block text-sm text-soft">{NOTES[k]}</span></span>
          </label>
        ))}
        <label className="flex min-h-12 cursor-pointer items-center gap-3 rounded-xl border border-line bg-white px-3 py-2.5">
          <span className="flex-1">Reasoning<span className="block text-sm text-soft">The writer thinks first. This is slower.</span></span>
          <input type="checkbox" role="switch" checked={prefs.reasoning} onChange={e => set({ reasoning: e.target.checked })}
            className={SWITCH} />
        </label>
        {ad && <p className="note">Used for your next message.</p>}
      </fieldset>

      {!still && <><fieldset className="mt-6" disabled={ad?.busy}>
        <legend className="mb-2 font-semibold">Sound</legend>
        {ad && !now ? <p className="note">You can change the sound after the script is written.</p> : (
          <>
            <Switch name="Spoken voice" note={speaks ? 'A narrator speaks.' : 'Nobody speaks.'} on={speaks}
              change={on => (now ? ad!.setSpeaks(on) : set({ speak: on }))} />
            <Switch name="Music" note={music ? 'Music plays.' : 'No music.'} on={music}
              change={on => (now ? ad!.setMusic(on) : set({ music: on }))} />
            {speaks && <>
              <h3 className="mb-2 mt-4">Voice model</h3>
            {Object.entries(VOICE_MODELS).map(([k, m]) => {
              const speaks = m.languages.includes(language);
              return (
                <label className={CHOICE} key={k}>
                  <input type="radio" name="voiceModel" className="size-4 accent-good" disabled={!speaks} checked={voice.engine === k} onChange={() => pick(k)} />
                  <span>{m.name}{!speaks && <span className="block text-sm text-soft">Does not speak {LANGUAGES[language]}</span>}</span>
                </label>
              );
            })}
            {speakers.length > 0 && (
              <label className="field">Speaker
                <select value={voice.speaker} onChange={e => pick(voice.engine, e.target.value)}>{speakers.map(v => <option key={v} value={v}>{title(v)}</option>)}</select>
              </label>
            )}
            {MOOD_ENGINES.includes(voice.engine) ? (
              <label className="field">Mood
                <select value={mood} onChange={e => (now ? ad!.setMood(e.target.value) : set({ mood: e.target.value }))}>
                  {(MOODS.includes(mood) ? MOODS : [mood, ...MOODS]).map(v => <option key={v} value={v}>{title(v)}</option>)}
                </select>
              </label>
            ) : <p className="note">{VOICE_MODELS[voice.engine]?.name} has no mood setting. Choose Libra TTS to pick one.</p>}
            {changed && <button type="button" className="btn mt-3 w-full" onClick={() => ad!.useVoice(voice.engine, voice.speaker)}>Use this voice</button>}
            </>}
          </>
        )}
      </fieldset>

      <fieldset className="mt-6" disabled={ad?.busy}>
        <legend className="mb-2 font-semibold">On screen</legend>
        {ad && !now ? <p className="note">You can change this after the script is written.</p> : (
          <>
            <Switch name="Captions" note={!captions ? 'No captions.' : speaks ? 'The spoken words as text.' : 'Needs the spoken voice.'} on={captions}
              change={on => (now ? ad!.setCaptions(on) : set({ captions: on }))} />
            <Switch name="AI label" note={aiLabel ? 'Shows "AI-generated person".' : 'Hidden. Some platforms require it.'} on={aiLabel}
              change={on => (now ? ad!.setAiLabel(on) : set({ aiLabel: on }))} />
          </>
        )}
      </fieldset>

      {video && <fieldset className="mt-6"><legend className="font-semibold">Video</legend>{video}</fieldset>}
      </>}

      <h3 className="mb-2 mt-6">Also used</h3>
      <dl className="text-sm">
        {FIXED.map(([job, name]) => <div key={job} className="flex justify-between gap-3 py-1.5"><dt className="text-soft">{job}</dt><dd>{name}</dd></div>)}
      </dl>
    </>
  );
}
