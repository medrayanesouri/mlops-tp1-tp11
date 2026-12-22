"""Services locaux pour verification : python tests/services.py start|stop."""
import json
import subprocess
import sys
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATE = ROOT / '.processes.json'
LOGS = ROOT / 'preuves'
LOGS.mkdir(exist_ok=True)
commands = {
    'flask': (ROOT, ['-m','flask','--app','web_flask/app','run','--port','5002']),
    'flask_v1': (ROOT, ['-m','flask','--app','web_flask/app_v1','run','--port','5001']),
    'django': (ROOT / 'web_django', ['manage.py','runserver','8083','--noreload']),
    'muet': (ROOT, ['muet.py']),
    'expo': (ROOT / 'app_mobile/dist', ['-m','http.server','8081','--bind','127.0.0.1']),
    'flutter': (ROOT / 'app_fraude/build/web', ['-m','http.server','8082','--bind','127.0.0.1']),
}
if sys.argv[1] == 'stop':
    if STATE.exists():
        for pid in json.loads(STATE.read_text()).values():
            try:
                subprocess.run(['taskkill','/PID',str(pid),'/T','/F'],capture_output=True)
            except OSError:
                pass
        STATE.unlink()
elif STATE.exists():
    print('Services deja lances, utiliser stop avant start.')
else:
    processes = {}
    for name, (cwd, args) in commands.items():
        with (LOGS / f'{name}.log').open('w') as log:
            proc = subprocess.Popen([sys.executable, *args],cwd=cwd,stdout=log,
                stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
            processes[name] = proc.pid
    STATE.write_text(json.dumps(processes))
    print('Services lances :', ', '.join(processes))
