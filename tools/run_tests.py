#!/usr/bin/env python3
"""Run EX authored tests, using optional private original BOOT/MAP inputs."""
import argparse,json,os,subprocess,sys
from pathlib import Path

def main():
 p=argparse.ArgumentParser();p.add_argument('--boot',type=Path,required=True);p.add_argument('--map-eff',type=Path,required=True);p.add_argument('--out',type=Path);a=p.parse_args()
 root=Path(__file__).resolve().parents[1];boot=a.boot.resolve();bank=a.map_eff.resolve();results=[]
 env=dict(os.environ,SRWEX_BOOT=str(boot),PYTHONDONTWRITEBYTECODE='1')
 for f in sorted(root.rglob('test*.py')):
  if any(part in ('private','__pycache__')for part in f.relative_to(root).parts):continue
  args=[]
  if f.name in ('test_stage_title_plan.py','test_title_exit.py','test_title_character_candidate.py','test_title_fade_candidate.py'):args=[str(boot),str(bank)]
  if f.name in ('test_map_cutin_plan.py','test_presentation_bundle.py'):args=['--boot',str(boot),'--map-eff',str(bank)]
  if f.name=='test_f_battle_flow.py':args=[str(boot)]
  if f.name=='test_loader.py':args=['--support',str(root/'implementation/loader')]
  r=subprocess.run([sys.executable,str(f),*args],cwd=f.parent,env=env,capture_output=True,text=True)
  results.append({'file':str(f.relative_to(root)),'returncode':r.returncode,'stdout':r.stdout,'stderr':r.stderr});print(f.relative_to(root),r.returncode,flush=True)
 report={'modules':len(results),'failed':sum(bool(x['returncode'])for x in results),'game_execution':False,'results':results}
 if a.out:a.out.write_text(json.dumps(report,indent=2)+'\n')
 return int(report['failed']>0)
if __name__=='__main__':raise SystemExit(main())
