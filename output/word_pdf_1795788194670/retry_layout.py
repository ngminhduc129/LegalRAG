from run import *
import subprocess
helper=root/'read_existing_layout.ps1'
for r in pairs:
 if len(r['files']) != 1 or not r['files'][0]['docx'].startswith('2026_'):continue
 f=r['files'][0];srcp=src/f['docx']; dest=root/reg[r['pdf']].document_id
 dest.mkdir(exist_ok=True)
 if (dest/'config.json').exists():continue
 copy=dest/'layout-copy.docx';shutil.copyfile(srcp,copy)
 try:
  subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-File',str(helper.resolve()),'-Source',str(copy.resolve()),'-OutputPath',str((dest/'part1.json').resolve())],check=True)
  run(r)
 except Exception:traceback.print_exc()
 finally:copy.unlink(missing_ok=True)

