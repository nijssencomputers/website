#!/usr/bin/env python3
"""Read-only private JSON export using the owner's existing Wrangler login.

Example: python3 tools/contact_totals.py --database nc-contact --from 2026-12-01 --until 2026-12-31
No public endpoint, account changes, credentials or writes.
"""
import argparse
import datetime
import re
import subprocess

def query(start, until):
    start=datetime.date.fromisoformat(start).isoformat()
    until=datetime.date.fromisoformat(until).isoformat()
    if start>until: raise ValueError('Begindatum ligt na einddatum')
    return "SELECT day, button, count FROM contact_counts WHERE day >= '%s' AND day <= '%s' ORDER BY day, button" % (start, until)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--database',required=True)
    p.add_argument('--from',dest='start',required=True)
    p.add_argument('--until',required=True)
    args=p.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,62}',args.database): p.error('Ongeldige databasenaam')
    try: sql=query(args.start,args.until)
    except ValueError as e: p.error(str(e))
    try:
        result=subprocess.run(['wrangler','d1','execute',args.database,'--remote','--json','--command',sql],check=False)
    except FileNotFoundError: p.exit(1,'Wrangler ontbreekt; gebruik de bestaande beheerdersomgeving.\n')
    raise SystemExit(result.returncode)
if __name__=='__main__': main()
