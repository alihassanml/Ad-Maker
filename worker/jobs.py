"""The job queue, in one SQLite file on this PC. The website adds the first job of a run, the worker does the rest."""
import json
import sqlite3
import time
from pathlib import Path

MAX_TRIES = 2
SCHEMA = (Path(__file__).resolve().parent / "schema.sql").read_text(encoding="utf-8")


class Jobs:
    def __init__(self, file):
        self.file = Path(file)
        self.file.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.file, timeout=15, isolation_level=None)
        self.db.row_factory = sqlite3.Row
        self.db.execute("pragma journal_mode = wal")   # the website can read while the worker writes
        self.db.executescript(SCHEMA)

    def close(self):
        self.db.close()

    def add(self, ad_id, run, step, model, sort, data=None, optional=False):
        # The user pressed Stop: a step that was just finishing must not queue more work for this run.
        if self.db.execute("select 1 from job where ad_id = ? and run = ? and status = 'cancelled' limit 1", (ad_id, run)).fetchone():
            return None
        key = f"{ad_id}:{run}:{step}"
        self.db.execute(
            "insert into job (ad_id, run, step, model, sort, request_key, input, optional, created_at) "
            "values (?,?,?,?,?,?,?,?,?) on conflict (request_key) do nothing",
            (ad_id, run, step, model, sort, key, json.dumps(data or {}, ensure_ascii=False), int(optional), time.time()))
        return self.db.execute("select id from job where request_key = ?", (key,)).fetchone()["id"]

    def get(self, job_id):
        return self.db.execute("select * from job where id = ?", (job_id,)).fetchone()

    def take(self, enabled, loaded=None):
        """Next job. A job waits for the earlier steps of its run, and for older runs of the same ad.
        Quick code jobs go first, then the model that is already loaded, so we change models as little as possible."""
        marks = ",".join("?" * len(enabled))
        self.db.execute("begin immediate")
        try:
            row = self.db.execute(
                f"select id from job j where status = 'waiting' and model in ({marks}) and not exists ("
                "  select 1 from job e where e.ad_id = j.ad_id and ("
                "    (e.run = j.run and e.sort < j.sort and e.status != 'done')"
                "    or (e.run < j.run and e.status in ('waiting','running')))) "
                "order by model = 'code' desc, model = ? desc, sort, id limit 1", (*enabled, loaded or "")).fetchone()
            if row:
                self.db.execute("update job set status = 'running', tries = tries + 1, started_at = ?, progress = null, "
                                "error = null where id = ?", (time.time(), row["id"]))
            self.db.execute("commit")
        except BaseException:
            self.db.execute("rollback")
            raise
        return self.get(row["id"]) if row else None

    def done(self, job_id, output=None):
        self.db.execute("update job set status = 'done', output = ?, finished_at = ? where id = ? and status = 'running'",
                        (json.dumps(output, ensure_ascii=False), time.time(), job_id))

    def fail(self, job_id, error, retry=True):
        """Try once more, then fail. If the step is optional, the ad goes on without it."""
        job = self.get(job_id)
        if job["status"] != "running":        # the user cancelled it
            return
        now = time.time()
        if retry and job["tries"] < MAX_TRIES:
            self.db.execute("update job set status = 'waiting', error = ? where id = ?", (error, job_id))
        elif job["optional"]:
            self.db.execute("update job set status = 'done', error = ?, finished_at = ? where id = ?", (error, now, job_id))
        else:
            self.db.execute("begin immediate")
            self.db.execute("update job set status = 'failed', error = ?, finished_at = ? where id = ?", (error, now, job_id))
            self.db.execute("update job set status = 'cancelled', finished_at = ? where ad_id = ? and run = ? "
                            "and status = 'waiting'", (now, job["ad_id"], job["run"]))
            self.db.execute("commit")

    def cancel_ad(self, ad_id):
        self.db.execute("update job set status = 'cancelled', finished_at = ? where ad_id = ? "
                        "and status in ('waiting','running')", (time.time(), ad_id))

    def progress(self, job_id, text):
        self.db.execute("update job set progress = ? where id = ? and status = 'running'", (text, job_id))

    def alive(self, now=None):
        """The website reads this to know that the worker is running."""
        self.db.execute("insert into state values ('worker', ?) on conflict (key) do update set value = excluded.value",
                        (str(time.time() if now is None else now),))

    def rescue(self):
        """Call only at worker start. A job that is still 'running' was cut off by a crash or a restart."""
        rows = self.db.execute("select id from job where status = 'running'").fetchall()
        for r in rows:
            self.fail(r["id"], "The app was closed before this step was finished.")
        return len(rows)
