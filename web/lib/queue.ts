import { mkdirSync, readFileSync } from 'node:fs';
import path from 'node:path';
import { DatabaseSync } from 'node:sqlite';
import type { Step, Turn } from './types';

// The same SQLite file that the Python worker uses.
const ROOT = path.resolve(process.cwd(), '..');
const DATA = process.env.DATA_DIR ?? path.join(ROOT, 'data');
const g = globalThis as unknown as { adQueue?: DatabaseSync };

function db() {
  if (!g.adQueue) {
    mkdirSync(DATA, { recursive: true });
    const d = new DatabaseSync(path.join(DATA, 'queue.db'));
    d.exec('pragma busy_timeout = 10000; pragma journal_mode = wal;');
    d.exec(readFileSync(path.join(ROOT, 'worker', 'schema.sql'), 'utf8'));
    g.adQueue = d;
  }
  return g.adQueue;
}

export class Busy extends Error {}

/** Starts a new run for this ad. Chat messages wait in line, one after the other. Other actions need the ad to be free,
 *  so a double click cannot make things twice. */
export function addRun(adId: string, step: 'start' | 'change' | 'chat', model: 'code' | 'qwen' | 'qwen9', input: object = {}) {
  const d = db();
  d.exec('begin immediate');
  try {
    const { n } = d.prepare("select count(*) as n from job where ad_id = ? and status in ('waiting','running')").get(adId) as { n: number };
    if (step !== 'chat' && n) throw new Busy('This ad is still being made. Wait or press Stop first.');
    if (n > 30) throw new Busy('Many messages are waiting. Let some be answered first.');
    const { run } = d.prepare('select coalesce(max(run), 0) + 1 as run from job where ad_id = ?').get(adId) as { run: number };
    d.prepare('insert into job (ad_id, run, step, model, sort, request_key, input, created_at) values (?, ?, ?, ?, 0, ?, ?, ?)')
      .run(adId, run, step, model, `${adId}:${run}:${step}`, JSON.stringify(input), Date.now() / 1000);
    d.exec('commit');
  } catch (e) {
    d.exec('rollback');
    throw e;
  }
}

export function forget(adId: string) {
  const d = db();
  d.exec('begin immediate');
  try {
    const { n } = d.prepare("select count(*) as n from job where ad_id = ? and status in ('waiting','running')").get(adId) as { n: number };
    if (n) throw new Busy('This is still being made. Press Stop in its chat first.');
    d.prepare('delete from job where ad_id = ?').run(adId);
    d.exec('commit');
  } catch (e) {
    d.exec('rollback');
    throw e;
  }
}

export function cancel(adId: string) {
  // Only what is being made now. Messages written after it stay in line and are still answered.
  db().prepare(`update job set status = 'cancelled', finished_at = ? where ad_id = ? and status in ('waiting','running') and run = ${ACTIVE}`)
    .run(Date.now() / 1000, adId, adId);
}

type Row = { step: string; status: string; progress: string | null; error: string | null; model: string; started_at: number | null };

/** The oldest run that is not finished: the one being worked on now. */
const ACTIVE = "(select min(run) from job where ad_id = ? and status in ('waiting','running'))";

/** The newest run of an ad: is it working, finished or failed, and which steps does it have? */
export function lastRun(adId: string): { state: 'none' | 'making' | 'done' | 'failed'; error: string | null; steps: Step[] } {
  const rows = db().prepare(`select step, status, progress, error, model, started_at from job where ad_id = ? and run = coalesce(${ACTIVE}, (select max(run) from job where ad_id = ?)) order by sort, id`)
    .all(adId, adId, adId) as unknown as Row[];
  if (!rows.length) return { state: 'none', error: null, steps: [] };
  const usual = db().prepare("select avg(finished_at - started_at) as s from (select started_at, finished_at from job where step = ? and status = 'done' and error is null order by id desc limit 10)");
  const steps = rows.map(r => ({ step: r.step, status: r.status, progress: r.progress, started: r.started_at, usual: (usual.get(r.step) as { s: number | null }).s }));
  const failed = rows.find(r => r.status === 'failed');
  if (failed) return { state: 'failed', error: failed.error, steps };
  if (rows.some(r => r.status === 'waiting' || r.status === 'running')) return { state: 'making', error: null, steps };
  if (rows.some(r => r.status === 'cancelled')) return { state: 'failed', error: 'You stopped this.', steps };
  return { state: 'done', error: null, steps };
}

/** The chat messages of an ad, oldest first. */
export function chatTurns(adId: string): Turn[] {
  const rows = db().prepare("select run, step, status, input, output, error from job where ad_id = ? and run in (select run from job where ad_id = ? and step = 'chat') order by run, sort, id")
    .all(adId, adId) as unknown as (Row & { run: number; input: string; output: string | null })[];
  const active = Math.min(...rows.filter(r => r.status === 'waiting' || r.status === 'running').map(r => r.run));
  return [...new Set(rows.map(r => r.run))].map(run => {
    const jobs = rows.filter(r => r.run === run);
    const chat = jobs.find(r => r.step === 'chat')!;
    const failed = jobs.find(r => r.status === 'failed');
    const working = jobs.some(r => r.status === 'waiting' || r.status === 'running');
    const cancelled = jobs.some(r => r.status === 'cancelled');
    const drawing = jobs.some(r => r.step === 'prompt' || r.step === 'image');
    const drawn = jobs.find(r => r.step === 'image')?.output;
    const image: string | null = drawn ? JSON.parse(drawn)?.image ?? null : null;
    // A message that started an ad is answered at once. The ad's own progress and errors are shown below it.
    if (chat.status === 'done' && jobs.some(r => r.step === 'brand'))
      return { run, say: String(JSON.parse(chat.input).say ?? ''), reply: chat.output ? JSON.parse(chat.output)?.reply ?? null : null, state: 'done' as const, error: null, drawing, image };
    return {
      run, say: String(JSON.parse(chat.input).say ?? ''), reply: chat.output ? JSON.parse(chat.output)?.reply ?? null : null,
      state: failed ? 'failed' : working ? (run > active ? 'queued' : 'making') : cancelled ? 'failed' : 'done',
      error: failed ? failed.error : !working && cancelled ? 'You stopped this.' : null, drawing, image,
    };
  });
}

/** The steps that run or wait now, in one line for the one GPU. */
export function queue() {
  return (db().prepare("select ad_id as adId, step, model, status, progress from job where status in ('waiting','running') order by status = 'running' desc, id limit 30").all() as unknown as
    { adId: string; step: string; model: string; status: string; progress: string | null }[]).map(r => ({ ...r }));
}

/** The ad that is being worked on, so the first screen can lead back to it after a refresh. */
export function activeAd(): string | null {
  const row = db().prepare("select ad_id as id from job where status in ('waiting','running') order by status = 'running' desc, id desc limit 1").get() as { id: string } | undefined;
  return row?.id ?? null;
}

export function workerOn() {
  const row = db().prepare("select value from state where key = 'worker'").get() as { value: string } | undefined;
  return !!row && Date.now() / 1000 - Number(row.value) < 20;
}
