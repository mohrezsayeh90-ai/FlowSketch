import json
from pathlib import Path

directory = Path('verification-output')
baseline = json.loads((directory / 'local.json').read_text())
engines = {}
for path in sorted(directory.glob('public-*.json')):
    result = json.loads(path.read_text())
    fields = {}
    for case, values in result.get('fields', {}).items():
        local = baseline.get('fields', {}).get(case)
        if local is None:
            continue
        deltas = [abs(a-b) for a,b in zip(local['data'], values['data'], strict=True)]
        fields[case] = {
            'components': len(deltas), 'max_absolute_difference': max(deltas),
            'equal_walls': local['walls'] == values['walls'],
            'equal_geometry': local['geometry'] == values['geometry'],
        }
    engines[path.stem] = {
        'browser':result['browser'], 'transport':result['transport'], 'checks':result['checks'],
        'local_comparison':fields, 'worker_count':result.get('worker_count'),
        'worker_errors':result.get('worker_errors'), 'diagnostics':result['diagnostics'],
        'heap_usage':result.get('end_heap_usage'),
        'matching_csv':{
            name: result['checks'][name]['detail']['sha256'] == baseline['checks'][name]['detail']['sha256']
            for name in ('flow field CSV', 'FEM comparison', 'Case Study Lab and export')
            if result['checks'].get(name,{}).get('status') == baseline['checks'].get(name,{}).get('status') == 'pass'
        },
    }
assert 'public-chromium' in engines
report = directory / 'Report.json'
report.write_text(json.dumps(engines,indent=2))
for name, data in engines.items():
    print(name, data.get('browser'), data['transport'])
    for check, test in data['checks'].items():
        print(f"  {test['status']}: {check}")
    print('  Comparison:', data['local_comparison'])
    print('  Matching CSV:', data['matching_csv'])
    print('  Workers and diagnostics:', data['worker_errors'], data['diagnostics'])
required = engines['public-chromium']
if required['transport']['final_url'] != 'https://mohrezsayeh90-ai.github.io/FlowSketch/':
    raise SystemExit('Chromium did not reach the canonical HTTPS page.')
if not required['local_comparison'] or any(
    case['max_absolute_difference'] != 0 or not case['equal_walls'] or not case['equal_geometry']
    for case in required['local_comparison'].values()
):
    raise SystemExit('Numerical outputs differ from the local baseline in Chromium.')
if any(result['status'] != 'pass' for result in required['checks'].values()) or required['worker_errors']:
    raise SystemExit('One or more Chromium production checks failed.')
