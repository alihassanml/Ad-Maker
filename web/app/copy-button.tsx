'use client';
import { useState } from 'react';
import Icon from './icons';

export default function CopyButton({ text }: { text: string }) {
  const [done, setDone] = useState(false);
  async function copy() {
    try { await navigator.clipboard.writeText(text); } catch { return; }
    setDone(true);
    setTimeout(() => setDone(false), 1500);
  }
  return (
    <button type="button" onClick={copy} title={done ? 'Copied' : 'Copy'} aria-label={done ? 'Copied' : 'Copy'}
      className="inline-flex size-8 items-center justify-center rounded-lg text-soft hover:bg-mist hover:text-ink">
      <Icon name={done ? 'check' : 'copy'} className="size-4" />
    </button>
  );
}
