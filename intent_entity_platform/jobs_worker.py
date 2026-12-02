"""Standalone worker for CITE's SQLite-backed analysis job queue.

Usage: python -m intent_entity_platform.jobs_worker
Set EXIT_WHEN_EMPTY=1 for CI smoke tests.
"""
import os
import time

from .utils import jobs
from .utils.observability import configure_logging, bind_context, reset_context

try:
    from .core.engine import PlatformEngine  # registers imports early in workers
except Exception:
    PlatformEngine = None


def main():
    configure_logging()
    once = os.environ.get('EXIT_WHEN_EMPTY', '').lower() in ('1', 'true', 'yes')
    while True:
        token = bind_context(worker='cite-jobs')
        try:
            jobs.run_worker(poll_interval=0.5, once=once)
        except Exception as exc:
            import logging
            logging.getLogger('cite.worker').exception('worker iteration failed: %s', exc)
        finally:
            reset_context(token)
        if once:
            break
        time.sleep(0.1)


if __name__ == '__main__':
    main()
