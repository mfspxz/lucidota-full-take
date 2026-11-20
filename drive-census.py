#!/usr/bin/env python3
"""Read-only Drive census: page files.list, append manifest jsonl.
Never deletes, never modifies. Resumable: skips pages already written
only if --resume and a checkpoint token file exists."""
import json, subprocess, sys, os
OUT = os.path.expanduser('~/workspace/full-take/drive-census.jsonl')
TOKEN_FILE = os.path.expanduser('~/workspace/full-take/drive-census.token')
def run(params):
    r = subprocess.run(['/opt/hatch/bin/hatch_gws_cli', 'drive', 'files', 'list',
                        '--params', json.dumps(params)], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        raise RuntimeError(r.stdout[-500:] + r.stderr[-500:])
    return json.loads(r.stdout)
def main():
    token = None
    if '--resume' in sys.argv and os.path.exists(TOKEN_FILE):
        token = open(TOKEN_FILE).read().strip() or None
    n = 0
    # count existing lines for resume reporting
    if os.path.exists(OUT):
        n = sum(1 for _ in open(OUT))
    while True:
        params = {'pageSize': 1000, 'fields': 'files(id,name,mimeType,size,modifiedTime,parents),nextPageToken'}
        if token: params['pageToken'] = token
        d = run(params)
        with open(OUT, 'a') as f:
            for fi in d.get('files', []):
                f.write(json.dumps(fi) + '\n'); n += 1
        token = d.get('nextPageToken')
        if token:
            open(TOKEN_FILE, 'w').write(token)
        else:
            if os.path.exists(TOKEN_FILE): os.remove(TOKEN_FILE)
            break
        print(f'census: {n} files so far', flush=True)
    print(f'CENSUS DONE: {n} files')
main()
