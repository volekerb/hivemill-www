"""Build responsive console assets from reviewed 1920x1080 browser captures."""
import argparse
from pathlib import Path
import hashlib
import json
import re
import subprocess
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent
VIEWS={'home-current':'home','goals-current':'goals','goal-current':'goal','agents-current':'agents','tasks':'tasks'}
def main():
 p=argparse.ArgumentParser();p.add_argument('--factory',type=Path,required=True);a=p.parse_args()
 cfg=json.loads((ROOT/'demo/source.json').read_text())
 if subprocess.check_output(['git','-C',str(a.factory),'rev-parse','HEAD'],text=True).strip()!=cfg['sha']:raise ValueError('Capture source must match release pin')
 entries=json.loads((ROOT/'assets/img/SOURCES.json').read_text())
 for e in entries:
  view=next((v for v in VIEWS if e['file'].startswith(v+'-')),None)
  if not view:continue
  theme='dark' if '-dark-' in e['file'] else 'light';density=2 if '-2x.' in e['file'] else 1
  rel=f'assets/brand/captures/native-v060/{VIEWS[view]}-{theme}.jpg';source=ROOT/rel;raw=source.read_bytes()
  size=(960*density,540*density)
  with Image.open(source) as im:
   if im.size!=(1920,1080):raise ValueError('Full-HD source required')
   output=im.convert('RGB') if density==2 else im.convert('RGB').resize(size,Image.Resampling.LANCZOS)
   output.save(ROOT/'assets/img'/e['file'],**({'lossless':True,'method':6} if e['file'].endswith('.webp') else {'optimize':True}))
  e.update(width=size[0],height=size[1],source_sha=cfg['sha'],source_path='go/internal/hm/assets/obs/; native console rendered by release screenshot fixtures',capture_path=rel,source_sha256=hashlib.sha256(raw).hexdigest(),crop='none; complete 1920x1080 viewport',capture_now='2026-12-08',kind='browser-capture',density=density)
 (ROOT/'assets/img/SOURCES.json').write_text(json.dumps(entries,indent=1)+'\n')
 for page in [ROOT/'index.html',*ROOT.glob('guides/*/index.html'),*ROOT.glob('factories/*/index.html')]:
  s=page.read_text()
  def dimensions(m):
   block=m.group()
   if any('/'+v+'-' in block for v in VIEWS):block=re.sub(r'width="\d+" height="\d+"','width="960" height="540"',block)
   return block
  page.write_text(re.sub(r'<picture>.*?</picture>',dimensions,s,flags=re.S))
if __name__=='__main__':main()
