"""Synthetic demonstration, not a live AI integration."""
from pathlib import Path
from tempfile import TemporaryDirectory
from orchestrator import Queue


def main():
    with TemporaryDirectory() as folder:
        queue = Queue(Path(folder) / 'demo.sqlite')
        try:
            queue.add('research', 30)
            queue.add('implementation', 20)
            queue.add('verification', 10)
            lease = queue.claim('worker-a')
            queue.handoff(lease, 'synthetic research checkpoint')
            while (lease := queue.claim('worker-b')) is not None:
                queue.finish(lease, 'synthetic completion: ' + lease.task_id)
            for row in queue.snapshot():
                print(row)
        finally:
            queue.close()


if __name__ == '__main__':
    main()
