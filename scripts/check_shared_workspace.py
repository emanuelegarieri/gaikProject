"""Manu-approved isolated shared-workspace integration check. No AI calls."""
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen, build_opener

ROOT = Path(__file__).resolve().parents[1]


def main():
    with TemporaryDirectory(prefix='matcher-check-') as data:
        sock=socket.socket();sock.bind(('127.0.0.1',0));port=sock.getsockname()[1];sock.close()
        base=f'http://127.0.0.1:{port}'
        env=dict(os.environ,MATCHER_DATA_DIR=data)
        def start():
            p=subprocess.Popen([sys.executable,'-m','uvicorn','app:app','--host','127.0.0.1','--port',str(port)],cwd=ROOT,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
            for _ in range(100):
                if p.poll() is not None: raise RuntimeError(p.stderr.read().decode())
                try:
                    urlopen(base+'/api/status',timeout=1).close();return p
                except OSError:time.sleep(.1)
            p.terminate();p.wait();raise RuntimeError('Startup timeout')
        def call(client,path,payload=None):
            req=Request(base+path,data=None if payload is None else json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
            with client.open(req,timeout=10) as r:return json.load(r)
        a,b=build_opener(),build_opener()
        p=start()
        try:
            sample=json.loads((ROOT/'sample.json').read_text())
            added=call(a,'/api/documents',sample)
            observed=call(b,'/api/workspace')
            assert added==observed and len(observed['documents'])==3
            try:call(b,'/api/documents',sample)
            except HTTPError as exc:assert exc.code==409
            else:raise AssertionError('Duplicate import accepted')
            before=call(a,'/api/workspace')
            p.terminate();p.wait(timeout=10);p=start()
            after=call(b,'/api/workspace')
            assert before==after
            report=call(a,'/api/reconcile',{})
            assert report['revision']==after['revision']
            print(json.dumps({'two_clients_share_records':True,'duplicate_import_rejected':True,'restart_persistence':True,'comparison_uses_shared_revision':True,'ai_calls':0}))
        finally:
            p.terminate();p.wait(timeout=10)


if __name__=='__main__':main()
