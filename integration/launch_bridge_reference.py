"""Core integration reference for recovered LFS 1.5 / TS17 sources.
The complete tested source is in the conversation archive. This file is not an installer.
"""
from pathlib import Path
import sys

def launch_args(*args):
    # When in src/theme_studio/extended.py, BASE is the parent src directory.
    base = Path(__file__).resolve().parent.parent
    return [sys.executable, '-I', '-B', '-u', '-c',
            'import sys,runpy; sys.path.insert(0,sys.argv.pop(1)); runpy.run_module("theme_studio",run_name="__main__")',
            str(base), *map(str,args)]

def job_args(job):
    return launch_args('--run-job',job)

# Restore command (GUI): shlex.join(ext.launch_args('--restore',path,'--yes'))
# Main GUI dispatch: subprocess.Popen(launch_args(), start_new_session=True)
# Keep the already-running process guard and context help entry in App.
