'use client';
import { useEffect, useState } from 'react';
import { IMAGE_SIZES, MAKES, QUALITIES, WRITERS } from '@/lib/types';

/** The user's model choice. Kept in the browser, so it is the same on every screen. */
export type Prefs = { writer: string; reasoning: boolean; voiceModel: string; speaker: string; speak: boolean; music: boolean; captions: boolean; aiLabel: boolean; mood: string; make: string; imageSize: string; imageQuality: string };
const START: Prefs = { writer: '9b', reasoning: false, voiceModel: '', speaker: '', speak: true, music: true, captions: true, aiLabel: false, mood: 'cheerful', make: 'auto', imageSize: 'auto', imageQuality: 'standard' };

export function usePrefs() {
  const [prefs, setPrefs] = useState(START);
  useEffect(() => {
    try {
      const saved = JSON.parse(localStorage.getItem('adPrefs') ?? '{}');
      setPrefs(p => ({ ...p, ...saved, writer: Object.hasOwn(WRITERS, saved.writer) ? saved.writer : p.writer,
        make: Object.hasOwn(MAKES, saved.make) ? saved.make : p.make,
        imageSize: Object.hasOwn(IMAGE_SIZES, saved.imageSize) ? saved.imageSize : p.imageSize,
        imageQuality: Object.hasOwn(QUALITIES, saved.imageQuality) ? saved.imageQuality : p.imageQuality }));
    } catch { /* a broken or blocked store means the defaults */ }
  }, []);
  const set = (part: Partial<Prefs>) => setPrefs(p => {
    const next = { ...p, ...part };
    try { localStorage.setItem('adPrefs', JSON.stringify(next)); } catch { /* only this visit, then */ }
    return next;
  });
  return [prefs, set] as const;
}
