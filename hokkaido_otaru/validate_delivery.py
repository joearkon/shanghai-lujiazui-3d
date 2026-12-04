"""Artifact and direct-route checks for the local Otaru delivery."""
import json,struct,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;WEB=ROOT/'web_viewer';report={}
for name,budget in [('otaru_1to1_draco.glb',2400000),('otaru_branches.glb',180000),('otaru_tengu.glb',900000),('snow_pine_hero.glb',45000)]:
    raw=(WEB/name).read_bytes();magic,version,length=struct.unpack_from('<4sII',raw)
    assert magic==b'glTF' and version==2 and length==len(raw)
    n,kind=struct.unpack_from('<II',raw,12);gltf=json.loads(raw[20:20+n]);assert 'KHR_draco_mesh_compression' in gltf['extensionsRequired'];assert len(raw)<=budget
    report[name]={'bytes':len(raw),'budget':budget,'meshes':len(gltf['meshes']),'valid_draco_glb':True}
for route in ['/','/tokyo','/otaru?from=tokyo&lang=en&tod=night','/otaru_1to1_draco.glb','/otaru_tengu.glb','/otaru_slopes.json','/otaru_mogami.json','/otaru_mogami.js','/otaru_yard.js','/otaru_bus.js','/otaru_north.js','/otaru_blocks.js','/otaru_optics.js','/otaru_funami.js','/otaru_funami.json','/otaru_visitors.js','/tex/tengu_ground.png','/tex/tengu_finish.png','/otaru_branches.glb','/tex/tengu_twigs_31.png','/tex/tengu_twigs_87.png','/tex/tengu_lanes.png','/tex/tengu_carves.png','/snow_pine_hero.glb','/otaru_canal_path.json','/otaru_lamps.json','/otaru_trees.json','/otaru_colliders.json']:
    u='http://localhost:8765'+route
    with urllib.request.urlopen(urllib.request.Request(u,method='HEAD'),timeout=10) as r:
        assert r.status==200 and r.url==u;report[route]='200 direct'
assert len(json.loads((WEB/'otaru_lamps.json').read_text()))==63
assert (WEB/'vendor/three/LICENSE').exists()
for name in ['asset_qa.json','asset_qa_pine.json','asset_qa_tengu.json','asset_qa_branches.json']:
    qa=json.loads((ROOT/'hokkaido_otaru'/name).read_text());assert qa['pass'] and not qa['errors'];report[name]={'pass':True,'accepted_warning_count':len(qa['warnings'])}
(ROOT/'hokkaido_otaru/validation_report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
print(json.dumps(report,ensure_ascii=False,indent=2))
