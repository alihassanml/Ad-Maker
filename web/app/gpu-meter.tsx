'use client';
import Link from 'next/link';
import { useEffect, useRef } from 'react';
import { useMachine } from './machine';

/** Live GPU memory at the foot of the side bar, on every screen. */
export default function GpuMeter() {
  const machine = useMachine();
  const gpu = machine?.gpu;
  // start.bat put a new version in place: load the page again, but never while something is typed and not sent.
  const build = useRef('');
  useEffect(() => {
    if (!machine?.build) return;
    if (!build.current) build.current = machine.build;
    else if (build.current !== machine.build && ![...document.querySelectorAll('textarea')].some(t => t.value)) location.reload();
  }, [machine]);

  if (!gpu) return null;
  const full = (gpu.usedMb / gpu.totalMb) * 100;
  return (
    <Link href="/settings" className="mt-auto rounded-lg bg-white/10 p-3 text-sm hover:bg-white/15 focus-visible:outline-white max-sm:hidden">
      <span className="flex justify-between gap-2"><span>GPU</span><span className="tabular-nums">{(gpu.usedMb / 1024).toFixed(1)} of {(gpu.totalMb / 1024).toFixed(1)} GB</span></span>
      <span role="meter" aria-label="GPU memory used" aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.round(full)} className="my-2 block h-1.5 overflow-hidden rounded-full bg-white/15">
        <span className={`block h-full rounded-full transition-[width] duration-700 ${full > 90 ? 'bg-red-400' : 'bg-emerald-400'}`} style={{ width: `${full}%` }} />
      </span>
      <span className="flex justify-between gap-2 text-white/60"><span>Load {gpu.load}%</span><span>{gpu.temperature} °C</span></span>
    </Link>
  );
}
