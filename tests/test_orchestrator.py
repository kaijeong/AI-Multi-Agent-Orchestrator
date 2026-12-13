from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from orchestrator import Queue, LeaseLost


class TestQueue(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.path = Path(self.temp.name) / 'queue.sqlite'
        self.now = 100
        self.q = Queue(self.path, clock=lambda: self.now)

    def tearDown(self):
        self.q.close()
        self.temp.cleanup()

    def test_priority_and_continuous_selection(self):
        for task, priority in [('b', 1), ('c', 2), ('a', 1)]:
            self.q.add(task, priority)
        order = []
        while (lease := self.q.claim('worker')) is not None:
            order.append(lease.task_id)
            self.q.finish(lease, 'verified')
        self.assertEqual(order, ['c', 'a', 'b'])
        self.assertTrue(all(r[1] == 'done' for r in self.q.snapshot()))

    def test_handoff_and_stale_owner(self):
        self.q.add('task')
        a = self.q.claim('a')
        self.q.handoff(a, 'step 1')
        b = self.q.claim('b')
        self.assertEqual(b.checkpoint, 'step 1')
        self.assertGreater(b.generation, a.generation)
        with self.assertRaises(LeaseLost):
            self.q.finish(a, 'stale')
        self.q.finish(b, 'step 2')

    def test_expiry_and_persistent_checkpoint(self):
        self.q.add('task')
        a = self.q.claim('a', 5)
        a = self.q.save(a, 'saved', 5)
        self.now += 5
        with self.assertRaises(LeaseLost):
            self.q.save(a, 'late')
        other = Queue(self.path, clock=lambda: self.now)
        try:
            b = other.claim('a')
            self.assertEqual(b.checkpoint, 'saved')
            self.assertGreater(b.generation, a.generation)
            with self.assertRaises(LeaseLost):
                other.finish(a, 'old generation')
        finally:
            other.close()

    def test_concurrent_claim(self):
        self.q.add('single')
        def claim(i):
            q = Queue(self.path, clock=lambda: self.now)
            try:
                return q.claim(f'w{i}')
            finally:
                q.close()
        with ThreadPoolExecutor(max_workers=8) as pool:
            leases = list(pool.map(claim, range(8)))
        self.assertEqual(sum(l is not None for l in leases), 1)

    def test_blocked_task_skipped(self):
        self.q.add('blocked', 10)
        self.q.add('ready', 1)
        a = self.q.claim('a')
        self.q.block(a, 'notes', 'approval required')
        b = self.q.claim('b')
        self.assertEqual(b.task_id, 'ready')
        self.q.finish(b, 'done')
        self.assertIsNone(self.q.claim('b'))

    def test_validation(self):
        with self.assertRaises(ValueError):
            self.q.add('')
        self.q.add('task')
        for ttl in (0, -1, 3601, True, 1.5):
            with self.assertRaises(ValueError):
                self.q.claim('w', ttl)
        a = self.q.claim('w')
        with self.assertRaises(ValueError):
            self.q.save(a, 'x' * 16385)
        self.q.finish(a, 'valid')

    def test_no_double_finish(self):
        self.q.add('task')
        a = self.q.claim('a')
        self.q.finish(a, 'done')
        with self.assertRaises(LeaseLost):
            self.q.finish(a, 'again')
        self.assertIsNone(self.q.claim('b'))


if __name__ == '__main__':
    unittest.main()
