'use client';
import Link from 'next/link';
import { useEffect, useState, type ReactNode } from 'react';
import { STEP_NAMES, WRITERS, type Machine } from '@/lib/types';
import { usePrefs } from '../prefs';
import TopBar from '../top-bar';

const gb = (bytes: number) => `${(bytes / 1024 ** 3).toFixed(1)} GB`;
const mbAsGb = (mb: number) => gb(mb * 1024 ** 2);

const Card = ({ title, children }: { title: string; children: ReactNode }) => (
  <section className="min-w-0 rounded-2xl border border-line p-5"><h2 className="mb-3 text-xl">{title}</h2>{children}</section>
);
const Fact = ({ name, children }: { name: string; children: ReactNode }) => <div><dt className="text-sm text-soft">{name}</dt><dd>{children}</dd></div>;
const Figure = ({ value, rest }: { value: string; rest: string }) => (
  <p className="mb-2 text-3xl font-semibold tabular-nums">{value} <span className="text-base font-normal text-soft">{rest}</span></p>
);

function Meter({ label, used, total }: { label: string; used: number; total: number }) {
  const full = total ? Math.min(100, (used / total) * 100) : 0;
  return (
    <div role="meter" aria-label={label} aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.round(full)} className="h-3 overflow-hidden rounded-full bg-line">
      <div className={`h-full rounded-full transition-[width] duration-700 ${full > 90 ? 'bg-bad' : 'bg-good'}`} style={{ width: `${full}%` }} />
    </div>
  );
}

export default function Settings() {
  const [m, setM] = useState<Machine | null>(null);
  const [lost, setLost] = useState(false);
  const [prefs, set] = usePrefs();

  useEffect(() => {
    let timer: ReturnType<typeof setTimeout>, stopped = false;
    const load = async () => {
      const data = await fetch('/api/system').then(r => (r.ok ? r.json() : null)).catch(() => null);
      if (stopped) return;
      if (data) setM(data);
      setLost(!data);
      timer = setTimeout(load, 2000);                 // the next one only after this one, so they never pile up
    };
    void load();
    return () => { stopped = true; clearTimeout(timer); };
  }, []);

  return (
    <main className="flex min-h-0 min-w-0 flex-col">
      <TopBar title="Settings" note={m && 'Updates every 2 seconds'} />
      <div className="page-body flex flex-col gap-5">
        {lost && <p className="text-bad" role="alert">The app is not answering. Is it still running?</p>}
        {!m ? !lost && <div aria-label="Reading your PC" className="skeleton h-48 rounded-2xl" /> : (
          <>
            <Card title="GPU memory">
              {m.gpu ? (
                <>
                  <Figure value={mbAsGb(m.gpu.usedMb)} rest={`of ${mbAsGb(m.gpu.totalMb)} used`} />
                  <Meter label="GPU memory used" used={m.gpu.usedMb} total={m.gpu.totalMb} />
                  <dl className="mt-4 grid grid-cols-2 gap-4 md:grid-cols-4">
                    <Fact name="Free">{mbAsGb(m.gpu.totalMb - m.gpu.usedMb)}</Fact>
                    <Fact name="GPU load">{m.gpu.load}%</Fact>
                    <Fact name="Temperature">{m.gpu.temperature} °C</Fact>
                    <Fact name="Graphics card">{m.gpu.name}</Fact>
                  </dl>
                </>
              ) : <p className="note">The GPU could not be read. Check the NVIDIA driver.</p>}
            </Card>

            <div className="grid gap-5 md:grid-cols-2">
              <Card title="RAM">
                <Figure value={gb(m.ram.total - m.ram.free)} rest={`of ${gb(m.ram.total)} used`} />
                <Meter label="RAM used" used={m.ram.total - m.ram.free} total={m.ram.total} />
              </Card>
              {m.disk && (
                <Card title="Disk">
                  <Figure value={gb(m.disk.free)} rest={`free of ${gb(m.disk.total)}`} />
                  <Meter label="Disk used" used={m.disk.total - m.disk.free} total={m.disk.total} />
                </Card>
              )}
            </div>

            <Card title="AI worker">
              <p>{m.workerOn ? <span className="text-good">Running</span> : <span className="text-bad">Not running. Open the app with start.bat.</span>}</p>
              <h3 className="mb-1 mt-4">Queue</h3>
              {m.queue.length === 0 ? <p className="text-sm text-soft">Nothing is running or waiting. The GPU is free for the next ad.</p> : (
                <>
                  <p className="mb-2 text-sm text-soft">One model uses the GPU at a time. The rest wait in line.</p>
                  <ol className="text-sm">
                    {m.queue.map((j, i) => (
                      <li key={`${j.adId} ${j.step}`} className="flex items-center gap-3 border-b border-line py-2.5 last:border-0">
                        <span className={`size-2 shrink-0 rounded-full ${j.status === 'running' ? 'animate-pulse bg-good' : 'bg-line'}`} />
                        <Link href={`/ad/${j.adId}`} className="min-w-0 flex-1 truncate">{j.title}</Link>
                        <span className="shrink-0">{STEP_NAMES[j.step] ?? j.step}{j.progress && j.status === 'running' ? `, ${j.progress}` : ''}</span>
                        <span className="w-20 shrink-0 text-right text-soft">{j.status === 'running' ? 'Running' : `Place ${i + 1}`}</span>
                      </li>
                    ))}
                  </ol>
                </>
              )}
            </Card>
          </>
        )}

        <Card title="Defaults">
          <label className="field mt-0 max-w-xs">Writer model
            <select value={prefs.writer} onChange={e => set({ writer: e.target.value })}>{Object.entries(WRITERS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select>
          </label>
          <label className="mt-3 flex min-h-11 items-center gap-3"><input type="checkbox" className="size-5 accent-good" checked={prefs.reasoning} onChange={e => set({ reasoning: e.target.checked })} />Reasoning, slower</label>
        </Card>

        {m && (
          <Card title="Models on this PC">
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm tabular-nums">
                <thead className="text-soft">
                  <tr>{['Model', 'Used for', 'On disk', 'GPU memory to start', 'Status'].map(h => <th key={h} className="border-b border-line py-2 pr-4 font-normal">{h}</th>)}</tr>
                </thead>
                <tbody>
                  {m.models.map(x => (
                    <tr key={x.name} className="border-b border-line last:border-0 *:py-2.5 *:pr-4">
                      <td>{x.name}</td><td>{x.job}</td><td>{x.installed ? gb(x.bytes) : ''}</td><td>{mbAsGb(x.needsMb)}</td>
                      <td className={x.installed ? 'text-good' : 'text-bad'}>{x.installed ? 'Installed' : 'Missing'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        )}
      </div>
    </main>
  );
}
