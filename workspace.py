"""One shared workspace for a single server process/instance.

Atomic JSON snapshots and a process lock avoid lost concurrent additions. Azure must
run one worker on one instance; use a database before scaling horizontally.
"""
from pathlib import Path
from threading import RLock
from tempfile import gettempdir
import json
import os

DATA = Path(os.environ.get('MATCHER_DATA_DIR', Path(gettempdir()) / 'gaik-matcher-shared'))
DATA.mkdir(parents=True, exist_ok=True)
STATE = DATA / 'workspace.json'
LOCK = RLock()


def read():
    with LOCK:
        return json.loads(STATE.read_text(encoding='utf-8')) if STATE.exists() else {'revision': 0, 'documents': []}


def add(documents):
    with LOCK:
        state = read()
        existing = {d['id'] for d in state['documents']}
        incoming = [d['id'] for d in documents]
        if len(set(incoming)) != len(incoming) or existing.intersection(incoming):
            raise ValueError('These document IDs already exist in the shared project. No documents added.')
        state['documents'].extend(documents)
        state['revision'] += 1
        temp = DATA / 'workspace.pending.json'
        temp.write_text(json.dumps(state), encoding='utf-8')
        os.replace(temp, STATE)
        return state
