'use client';
import { useEffect, useState } from 'react';
import type { Machine } from '@/lib/types';

/** GPU, RAM and queue of this PC, read again every few seconds while the tab is visible. */
export function useMachine(every = 3000) {
  const [machine, setMachine] = useState<Machine | null>(null);
  useEffect(() => {
    let timer: ReturnType<typeof setTimeout>, stopped = false;
    const load = async () => {
      if (!document.hidden) {
        const data: Machine | null = await fetch('/api/system').then(r => (r.ok ? r.json() : null)).catch(() => null);
        if (stopped) return;
        setMachine(data);
      }
      timer = setTimeout(load, every);
    };
    void load();
    return () => { stopped = true; clearTimeout(timer); };
  }, [every]);
  return machine;
}
