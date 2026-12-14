#!/bin/bash
# count new person events per camera/zone in a window
W=${1:-60}
python3 - "$W" <<'PY'
import json,subprocess,time,sys
w=int(sys.argv[1])
def api():
    out=subprocess.check_output(["docker","exec","frigate","curl","-s","http://127.0.0.1:5000/api/events?limit=100"],text=True)
    return json.loads(out)
t0=time.time()
ids={e['id'] for e in api()}
time.sleep(w)
new=[e for e in api() if e['id'] not in ids and e['start_time']>=t0]
from collections import Counter
c=Counter((e['camera'],tuple(e.get('zones') or [])) for e in new)
print(json.dumps({"window_s":w,"new_events":len(new),"by_camera_zone":{str(k):v for k,v in c.items()}},indent=1))
PY
