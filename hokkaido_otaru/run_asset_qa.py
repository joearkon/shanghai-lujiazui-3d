"""Check numerical mesh health; semantic city batches deliberately contain disconnected structures."""
import bpy,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,r'C:\Users\Administrator\.agents\skills\blender-asset-qa\scripts')
import qa_check
report=qa_check.run(profile='game',max_tris=3000)
(HERE/('asset_qa_branches.json' if 'winter_branches' in bpy.data.filepath else 'asset_qa_pine.json' if 'pine' in bpy.data.filepath else 'asset_qa_tengu.json' if 'tengu' in bpy.data.filepath else 'asset_qa.json')).write_text(json.dumps(report,indent=2,default=str))
print('ASSET_QA',json.dumps({'pass':report['pass'],'errors':report['errors'],'warnings':report['warnings']},default=str))
