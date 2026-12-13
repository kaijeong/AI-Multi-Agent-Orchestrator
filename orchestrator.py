"""Offline task coordinator; no provider calls or external side effects."""
from dataclasses import dataclass
from pathlib import Path
import sqlite3
import time
from contextlib import contextmanager


class LeaseLost(RuntimeError):
    """The caller no longer owns a live task lease."""


@dataclass(frozen=True)
class Lease:
    task_id: str
    worker: str
    generation: int
    checkpoint: str
    expires: int


class Queue:
    def __init__(self, path: str | Path, *, clock=time.time):
        self.clock = clock
        self.db = sqlite3.connect(path, isolation_level=None, timeout=5)
        self.db.execute('PRAGMA busy_timeout=5000')
        self.db.execute('''CREATE TABLE IF NOT EXISTS tasks (
            id TEXT PRIMARY KEY, priority INTEGER NOT NULL,
            state TEXT NOT NULL DEFAULT 'ready' CHECK(state IN ('ready','running','done','blocked')),
            worker TEXT, generation INTEGER NOT NULL DEFAULT 0,
            expires INTEGER NOT NULL DEFAULT 0, checkpoint TEXT NOT NULL DEFAULT '',
            reason TEXT NOT NULL DEFAULT '')''')

    def close(self):
        self.db.close()

    @contextmanager
    def _transaction(self):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            yield
            self.db.execute('COMMIT')
        except BaseException:
            self.db.execute('ROLLBACK')
            raise

    @staticmethod
    def _text(value):
        if not isinstance(value, str) or not value.strip() or len(value) > 256:
            raise ValueError('Expected a nonempty identifier of at most 256 characters')

    @staticmethod
    def _ttl(ttl):
        if type(ttl) is not int or not 1 <= ttl <= 3600:
            raise ValueError('Lease duration must be 1–3600 seconds')

    def add(self, task_id, priority=0):
        self._text(task_id)
        if type(priority) is not int or not -100000 <= priority <= 100000:
            raise ValueError('Invalid priority')
        self.db.execute('INSERT INTO tasks(id,priority) VALUES (?,?)', (task_id, priority))

    def claim(self, worker, ttl=60):
        self._text(worker)
        self._ttl(ttl)
        with self._transaction():
            now = int(self.clock())
            row = self.db.execute('''SELECT id,generation,checkpoint FROM tasks
                WHERE state='ready' OR (state='running' AND expires<=?)
                ORDER BY priority DESC,id ASC LIMIT 1''', (now,)).fetchone()
            if row is None:
                return None
            task_id, generation, checkpoint = row
            generation += 1
            expires = now + ttl
            self.db.execute('''UPDATE tasks SET state='running',worker=?,generation=?,expires=?,reason=''
                WHERE id=?''', (worker, generation, expires, task_id))
            return Lease(task_id, worker, generation, checkpoint, expires)

    def _change(self, lease, checkpoint, state, reason='', ttl=None):
        if not isinstance(checkpoint, str) or len(checkpoint) > 16384:
            raise ValueError('Checkpoint must be text of at most 16384 characters')
        with self._transaction():
            now = int(self.clock())
            expires = now + ttl if ttl is not None else 0
            result = self.db.execute('''UPDATE tasks SET checkpoint=?,state=?,reason=?,expires=?,worker=?
                WHERE id=? AND worker=? AND generation=? AND state='running' AND expires>?''',
                (checkpoint, state, reason, expires, lease.worker if state == 'running' else None,
                 lease.task_id, lease.worker, lease.generation, now))
            if result.rowcount != 1:
                raise LeaseLost('Lease expired, transferred, or already closed')
            if state == 'running':
                return Lease(lease.task_id, lease.worker, lease.generation, checkpoint, expires)

    def save(self, lease, checkpoint, ttl=60):
        self._ttl(ttl)
        return self._change(lease, checkpoint, 'running', ttl=ttl)

    def handoff(self, lease, checkpoint):
        self._change(lease, checkpoint, 'ready')

    def finish(self, lease, checkpoint):
        self._change(lease, checkpoint, 'done')

    def block(self, lease, checkpoint, reason):
        self._text(reason)
        self._change(lease, checkpoint, 'blocked', reason)

    def snapshot(self):
        return self.db.execute('SELECT id,state,generation,checkpoint,reason FROM tasks ORDER BY id').fetchall()
