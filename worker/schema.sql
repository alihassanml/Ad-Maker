-- The job queue. The website and the worker both use this file.
create table if not exists job (
  id integer primary key autoincrement,
  ad_id text not null,
  run integer not null,                   -- every Generate, change or retry is a new run
  step text not null,
  model text not null,                    -- 'code' means no AI model
  sort integer not null,                  -- order inside one run
  request_key text not null unique,
  input text not null default '{}',
  output text,
  status text not null default 'waiting'
    check (status in ('waiting','running','done','failed','cancelled')),
  optional integer not null default 0,    -- 1 = the ad continues if this step fails
  tries integer not null default 0,
  progress text,
  error text,
  created_at real not null, started_at real, finished_at real
);
create index if not exists job_waiting on job (status, sort, id);
create index if not exists job_ad on job (ad_id, run, sort);
-- One GPU, so the database itself refuses a second running job.
create unique index if not exists one_running_job on job (status) where status = 'running';
create table if not exists state (key text primary key, value text not null);
