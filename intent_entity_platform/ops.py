"""Operational CLI for CITE: database lifecycle, research checks, workers."""
import argparse
import json
import sys

from .utils import db_migrations, research
from .utils.observability import configure_logging


def main():
    parser = argparse.ArgumentParser(prog='cite-ops', description='CITE operations')
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('init-db', help='Create/upgrade SQLite schema and record version')
    sub.add_parser('reset-db', help='Delete the primary SQLite database (destructive)')
    sub.add_parser('db-status', help='Show DB path and schema version')
    sub.add_parser('check-research', help='Verify research claim freshness/sources')
    workers = sub.add_parser('run-worker', help='Run the analysis queue worker')
    workers.add_argument('--once', action='store_true')
    args = parser.parse_args()
    configure_logging()

    if args.command == 'init-db':
        print(json.dumps({'schema_version': db_migrations.migrate(),
                          **db_migrations.status()}, indent=2))
    elif args.command == 'reset-db':
        db_migrations.reset()
        print(json.dumps({'ok': True, 'reset': True}))
    elif args.command == 'db-status':
        print(json.dumps(db_migrations.status(), indent=2))
    elif args.command == 'check-research':
        print(json.dumps(research.verify_claims(180, head_check=True), indent=2))
    elif args.command == 'run-worker':
        from .utils import jobs
        jobs.run_worker(once=bool(getattr(args, 'once', False)))
    else:
        parser.print_help()
        sys.exit(2)


if __name__ == '__main__':
    main()
