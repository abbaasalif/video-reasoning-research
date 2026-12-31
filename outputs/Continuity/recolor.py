"""Exploratory post-freeze material intervention. Geometry and dynamics are unchanged."""
from render import *
for f in sorted(Path('scenes/test').glob('shutter*.json')):
    v=json.loads(f.read_text())
    for o in v['objects'][:4]:o['rgb']=[.49,.31,.105]
    g=Path('scenes/challenge',f.name)
    g.parent.mkdir(exist_ok=True,parents=True);g.write_text(json.dumps(v))
    render(g)
