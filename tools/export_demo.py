#!/usr/bin/env python3
"""Export the released Go console from a throwaway, fictional factory only."""
import argparse
from collections import deque
from contextlib import contextmanager
import hashlib
import html
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
from urllib.parse import parse_qsl, urlencode, urlsplit
from urllib.request import urlopen
from urllib.error import HTTPError

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'demo/source.json'
BASE_PATHS = ('/', '/tasks', '/board', '/goals', '/machines', '/spend', '/flow', '/quality', '/changelog', '/settings/agents')
ALLOWED = set(BASE_PATHS) | {'/task', '/goal', '/project', '/session', '/limits', '/models', '/settings', '/settings/limits', '/settings/projects', '/settings/models', '/settings/review', '/settings/machines', '/settings/skills', '/settings/mcp', '/settings/audit', '/settings/guardrails', '/settings/keys', '/settings/notifications', '/settings/theme'}
LINK = re.compile(r'<a\b([^>]*)>(.*?)</a>', re.S)
HREF = re.compile(r'\bhref="([^"]*)"')

def canonical(ref):
    u = urlsplit(html.unescape(ref))
    if u.scheme or u.netloc or u.path not in ALLOWED:
        return None
    q = [(k,v) for k,v in parse_qsl(u.query) if k not in ('theme','refresh')]
    return u.path + ('?' + urlencode(sorted(q)) if q else '')

def supported(route):
    q = dict(parse_qsl(urlsplit(route).query))
    return len(q) <= 1 and not ({'from','to','before','after','machine'} & q.keys())

def filename(route):
    if route == '/': return 'index.html'
    path = urlsplit(route).path.strip('/').replace('/', '-') or 'home'
    suffix = '-' + hashlib.sha256(route.encode()).hexdigest()[:10] if '?' in route else ''
    return path + suffix + '.html'

def render(raw, pages):
    def anchor(m):
        attrs, label = m.groups(); href = HREF.search(attrs)
        if not href: return m.group()
        value = html.unescape(href.group(1))
        if value.startswith('#'): return m.group()
        theme = dict(parse_qsl(urlsplit(value).query)).get('theme')
        if theme in ('auto','light','dark'):
            return f'<a href="#" data-demo-theme="{theme}">{label}</a>'
        if 'refresh=' in value:
            return '<span class="demo-unavailable">Fixed demo snapshot</span>'
        route = canonical(value)
        if route in pages:
            frag = urlsplit(value).fragment
            dest = filename(route) + ('#' + frag if frag else '')
            return '<a' + HREF.sub('href="' + html.escape(dest, quote=True) + '"', attrs) + '>' + label + '</a>'
        reason = 'Fictional pull request in the demo' if value.startswith('https://') else 'Not available in this read-only demo'
        return '<span class="demo-unavailable" title="' + reason + '">' + label + '</span>'
    raw = LINK.sub(anchor, raw)
    raw = raw.replace('/assets/obs/app.css', 'static/console-v060.css').replace('/assets/obs/', 'static/').replace('Signed in', 'Preview').replace('at most every 2s', 'fixed fictional sample')
    raw = re.sub(r'<meta http-equiv="refresh"[^>]*>', '', raw)
    raw = re.sub(r'<form\b[^>]*>(.*?)</form>', r'<div class="demo-form"><fieldset disabled title="Preview only: changes require your own factory">\1</fieldset></div>', raw, flags=re.S)
    raw = re.sub(r'<input\b[^>]*type="hidden"[^>]*>', '', raw)
    raw = re.sub(r'<script\b[^>]*>.*?</script>', '', raw, flags=re.S)
    raw = raw.replace('</head>', '<link rel="stylesheet" href="static/demo.css"><meta name="robots" content="noindex"><script src="static/theme-v060.js" defer></script></head>')
    banner = '<aside class="demo-banner"><strong>Hivemill v0.6.0 · Console demo</strong><span>Fictional data · No agents running</span><span>Demo snapshot · Read-only</span><a href="../">Back to Hivemill ↗</a></aside>'
    return raw.replace('<body>', '<body>' + banner)

@contextmanager
def demo_server(factory, tmp):
    module = tmp / 'go'
    shutil.copytree(factory/'go', module)
    shutil.copyfile(ROOT/'tools/console_demo_test.go', module/'internal/hm/public_console_demo_test.go')
    binary = tmp/'console-demo'
    subprocess.run(['go','test','-c','-o',str(binary),'./internal/hm'],cwd=module,check=True)
    ready = tmp/'ready'; user=tmp/'user'; user.mkdir()
    env={'PATH':'','HOME':str(user),'TMPDIR':str(tmp),'PUBLIC_DEMO_READY':str(ready),'TZ':'UTC'}
    with tempfile.TemporaryFile() as log:
        p=subprocess.Popen([str(binary),'-test.run=^TestPublicConsoleDemo$','-test.timeout=10m'],cwd=module/'internal/hm',env=env,stdout=log,stderr=log)
        try:
            for _ in range(150):
                if p.poll() is not None:
                    log.seek(0);raise RuntimeError('Isolated fixture exited: '+log.read().decode())
                if ready.exists():break
                time.sleep(.1)
            else:raise RuntimeError('Isolated fixture did not start')
            port=urlsplit(ready.read_text()).port
            for _ in range(100):
                with urlopen(ready.read_text()+'/',timeout=10) as r: warm=r.read().decode()
                if 'Calculating local transcript costs' not in warm: break
                time.sleep(.1)
            else:raise RuntimeError('Demo transcript pricing did not finish')
            yield port
        finally:
            p.terminate()
            try:p.wait(timeout=10)
            except subprocess.TimeoutExpired:p.kill();p.wait()

def export_demo(factory, out):
    factory, out = Path(factory).resolve(), Path(out).resolve()
    config = json.loads(SOURCE.read_text())
    sha = subprocess.check_output(['git','-C',str(factory),'rev-parse','HEAD'],text=True).strip()
    if sha != config['sha']: raise ValueError('Demo source must match the pinned release')
    if subprocess.check_output(['git','-C',str(factory),'status','--porcelain','--untracked-files=no']): raise ValueError('Demo source must be clean')
    if out.exists(): raise ValueError('Use a fresh output directory')
    with tempfile.TemporaryDirectory(prefix='hivemill-public-demo-') as tmp:
        with demo_server(factory, Path(tmp)) as port:
            queue, queued, pages = deque(BASE_PATHS), set(BASE_PATHS), {}
            while queue:
                route = queue.popleft(); print('Export', route, flush=True)
                try:
                    with urlopen(f'http://127.0.0.1:{port}'+route, timeout=30) as r: raw = r.read().decode()
                except HTTPError as error:
                    if error.code == 404 and route not in BASE_PATHS: continue
                    raise
                pages[route] = raw
                for ref in HREF.findall(raw):
                    target = canonical(ref)
                    if target and target not in queued and supported(target):
                        queued.add(target); queue.append(target)
                if len(queued)>600: raise RuntimeError('Unexpected route growth')
    out.mkdir(parents=True)
    for route, raw in pages.items(): (out/filename(route)).write_text(render(raw,pages))
    static = out/'static'; static.mkdir()
    src = factory/'go/internal/hm/assets/obs'
    shutil.copytree(src/'fonts',static/'fonts')
    css = (src/'app.css').read_text().replace('/assets/obs/', '')
    (static/'console-v060.css').write_text(css)
    shutil.copyfile(ROOT/'assets/css/native-demo.css', static/'demo.css')
    shutil.copyfile(ROOT/'assets/js/native-demo.js', static/'theme-v060.js')
    # Preserve the old primary entry URLs while showing the current console.
    aliases = {'resources.html':'/machines','tokens.html':'/spend','agents.html':'/settings/agents','throughput.html':'/flow'}
    for name, route in aliases.items(): (out/name).write_text(render(pages[route],pages))
    routes = {k:filename(k) for k in sorted(pages)}
    if config['routes']['count'] and len(pages)+len(aliases) != config['routes']['count']: raise RuntimeError('Demo route count changed; review navigation before updating the contract')
    manifest = {'source':config['source'],'sha':sha,'data':'Release screenshot fixtures; isolated test tools and synthetic resources; no live factory data','pages':len(pages),'routes':routes,'aliases':aliases}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(f'Exported {len(pages)} released console views to {out}')

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--factory',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();export_demo(a.factory,a.out)
