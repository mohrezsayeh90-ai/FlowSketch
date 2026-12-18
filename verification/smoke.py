import argparse
import csv
import hashlib
import io
import json
import math
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser()
parser.add_argument('url')
parser.add_argument('--report', required=True)
parser.add_argument('--engine', default='chromium')
parser.add_argument('--core-only', action='store_true')
args = parser.parse_args()
results = {'url': args.url, 'checks': {}, 'diagnostics': [], 'worker_count': 0}
field_ready = '#canvas[data-resolution=final]'
capture_field = """() => ({
    re: field.re, nx: field.nx, ny: field.ny,
    data: Array.from(field.data), walls: Array.from(field.walls),
    geometry: {bottom: geometry.bottom, top: geometry.top},
})"""

def run(name, action):
    start = time.perf_counter()
    try:
        detail = action()
        results['checks'][name] = {'status': 'pass', 'seconds': round(time.perf_counter()-start, 3), 'detail': detail}
    except Exception as error:
        results['checks'][name] = {'status': 'fail', 'seconds': round(time.perf_counter()-start, 3), 'detail': str(error)[:1100]}
    print(name, results['checks'][name]['status'], flush=True)
    Path(args.report).write_text(json.dumps(results, indent=2))

def setup(context):
    page = context.new_page()
    page.set_default_timeout(12000)
    page.on('pageerror', lambda error: results['diagnostics'].append(['pageerror', str(error)]))
    page.on('console', lambda message: results['diagnostics'].append(['console', message.type, message.text, message.location]) if message.type in ('error','warning') else None)
    page.on('requestfailed', lambda request: results['diagnostics'].append(['requestfailed', request.url, request.failure]))
    page.on('response', lambda response: results['diagnostics'].append(['http', response.url, response.status]) if response.status >= 400 else None)
    page.on('worker', on_worker)
    page.add_init_script("""(() => {
      window.__workerErrors = [];
      const NativeWorker = Worker;
      window.Worker = class extends NativeWorker {
        constructor(...args) {
          super(...args);
          this.addEventListener('error', e => __workerErrors.push(e.message || 'worker error event'));
          this.addEventListener('message', e => {
            if (e.data?.error || e.data?.type === 'error') __workerErrors.push(String(e.data.error || e.data.message));
          });
        }
      };
    })()""")
    response = page.goto(args.url, wait_until='load')
    assert response is None or response.ok
    results['transport'] = {'status': response.status if response else None,
                            'final_url': page.url}
    return page

def on_worker(worker):
    results['worker_count'] += 1

def click(selector):
    page.locator(selector).click()

def mode(index):
    page.keyboard.press(str(index + 1))
    page.wait_for_function('(i) => fieldIndex === i', arg=index)

def capture(name):
    page.locator(field_ready).wait_for(timeout=45000)
    field = page.evaluate(capture_field)
    assert (field['nx'], field['ny']) == (153,45)
    assert len(field['data']) == 153*45*3 and all(math.isfinite(x) for x in field['data'])
    results.setdefault('fields', {})[name] = field
    return {'re':field['re'],'grid':[field['nx'],field['ny']], 'range':[min(field['data']),max(field['data'])]}

def solve_example(name):
    click('#more')
    click('#examples-button')
    click(f'[data-example="{name}"]')
    return capture(name)

def download(selector, mime):
    with page.expect_download() as job:
        click(selector)
    artifact = job.value
    content = artifact.path().read_bytes()
    if mime == 'csv':
        rows = list(csv.reader(io.StringIO(content.decode('utf-8-sig'))))
        assert len(rows) > 1 and len(rows[0]) > 1
        return {'name':artifact.suggested_filename,'rows':len(rows)-1,'columns':rows[0],'sha256':hashlib.sha256(content).hexdigest(),
                'first_row':rows[1]}
    assert content.startswith(b'\x89PNG\r\n\x1a\n')
    return {'name':artifact.suggested_filename,'bytes':len(content)}

def draw():
    click('#new')
    points = [(260,250),(1000,250),(1000,510),(260,510),(260,250)]
    page.mouse.move(*points[0])
    page.mouse.down()
    for x,y in points[1:]:
        page.mouse.move(x, y, steps=20)
    page.mouse.up()
    page.wait_for_function("() => stage === 'draw'")
    wall = page.evaluate('() => [screen(.6,.95),screen(2.5,.73),screen(4.4,.95)]')
    page.mouse.move(*wall[0])
    page.mouse.down()
    for point in wall[1:]:
        page.mouse.move(*point, steps=18)
    page.mouse.up()
    page.mouse.click(*page.evaluate('() => screen(2.5,.45)'))
    return capture('drawn')

def visualize():
    for index in range(4):
        mode(index)
        assert page.evaluate('() => heatReady && Number.isFinite(scaleRange[0]) && Number.isFinite(scaleRange[1])')
    return 'Speed, axial velocity, transverse velocity and pressure rendered'

def streamline():
    mode(4)
    page.wait_for_function('() => streamPaths.length >= 13 && streamPaths[0].length > 20')
    return page.evaluate('() => ({mode:fieldIndex, paths:streamPaths.length, points:streamPaths[0].length})')

def particle(magnetic=False):
    mode(6 if magnetic else 5)
    if magnetic:
        page.locator('#mag-model').select_option('gradient')
        page.locator('#mag-strength').fill('2')
        old_position = page.evaluate('() => magnetPosition.slice()')
        page.mouse.move(*page.evaluate('() => screen(...magnetPosition)'))
        page.mouse.down()
        page.mouse.move(*page.evaluate('() => screen(3,1.18)'), steps=12)
        page.mouse.up()
        assert old_position != page.evaluate('() => magnetPosition.slice()')
    page.mouse.move(*page.evaluate('() => dock()'))
    page.mouse.down()
    page.mouse.move(*page.evaluate('() => screen(1,.55)'), steps=16)
    page.mouse.up()
    click('#flow-release')
    page.locator('#replay:enabled').wait_for(timeout=25000)
    result = page.evaluate('() => ({duration:trajectory.t, magnetic:fieldIndex===MAGNETIC})')
    assert result['duration'] > 0
    return result

def compare():
    mode(0)
    click('#compare-open')
    page.locator('#compare-result').wait_for(timeout=90000)
    result = download('#compare-csv', 'csv')
    page.keyboard.press('Escape')
    return result

def benchmark(index):
    click('#compare-open')
    click('#compare-bench-tab')
    try:
        page.locator('#benchmark-picker button').nth(index).click()
        click('#benchmark-run')
        page.wait_for_function("() => document.querySelector('#benchmark-status').textContent.startsWith('Recomputed')", timeout=90000)
        return {'case':page.locator('#benchmark-name').inner_text(),'reference':page.locator('#benchmark-reference').inner_text()}
    finally:
        page.keyboard.press('Escape')

def case_lab():
    click('#study-open')
    page.locator('#study[open]').wait_for()
    try:
        page.wait_for_function("() => document.querySelector('#st-chart').children.length > 0")
        return download('#st-csv','csv')
    finally:
        click('#st-close')

def inlet():
    click('#inlet-icon')
    page.locator('#inlet-dialog[open]').wait_for()
    page.locator('#in-presets button').filter(has_text='Skewed').first.click()
    info = download('#in-export','csv')
    click('#in-apply')
    return {'field':capture('variable_inlet'),'export':info}

def spring():
    page.keyboard.press('s')
    page.locator('#spring-tools').wait_for()
    click('#spring-run')
    page.locator('#spring-csv:enabled').wait_for(timeout=25000)
    return download('#spring-csv','csv')

def atlas():
    mode(8)
    page.locator('#atlas-panel').wait_for(timeout=45000)
    result = download('#atlas-export','csv')
    assert result['rows'] == 123
    return result

def viewport(browser, width, height):
    context = browser.new_context(viewport={'width':width,'height':height}, has_touch=True, is_mobile=args.engine!='firefox')
    phone = setup(context)
    try:
        phone.locator('#more').tap()
        phone.locator('#examples-button').tap()
        phone.locator('[data-example="straight"]').tap()
        phone.locator(field_ready).wait_for(timeout=45000)
        phone.locator('[data-mode-index="3"]').tap()
        detail = phone.evaluate("""() => ({
            viewport:[innerWidth,innerHeight], body:[document.body.scrollWidth,document.body.scrollHeight],
            canvas:[canvas.clientWidth,canvas.clientHeight], mode:fieldIndex,
            workers:__workerErrors, devicePixelRatio,
        })""")
        assert detail['viewport'] == [width,height]
        assert detail['body'][0] <= width and detail['canvas'] == [width,height]
        assert detail['mode'] == 3 and not detail['workers']
        return detail
    finally:
        context.close()

with sync_playwright() as pw:
    system_chromium = Path('/usr/bin/chromium')
    executable = str(system_chromium) if args.engine == 'chromium' and system_chromium.exists() else None
    browser = getattr(pw,args.engine).launch(executable_path=executable)
    results['browser'] = f'{args.engine} {browser.version}'
    context = browser.new_context(viewport={'width':1280,'height':780}, accept_downloads=True)
    page = setup(context)
    results['runtime'] = page.evaluate("""() => ({
        secureContext:isSecureContext, isolated:crossOriginIsolated, wasm:typeof WebAssembly,
        worker:typeof Worker, hardwareConcurrency:navigator.hardwareConcurrency,
        deviceMemory:navigator.deviceMemory, navigationMs:performance.getEntriesByType('navigation')[0].domContentLoadedEventEnd,
        usedJSHeapSize:performance.memory?.usedJSHeapSize,
    })""")
    run('straight DeepONet', lambda:solve_example('straight'))
    run('constricted DeepONet', lambda:solve_example('neck'))
    run('velocity and pressure', visualize)
    if not args.core_only:
        run('manual geometry', draw)
        run('streamlines', streamline)
        run('particle tracking', particle)
        run('magnetic control', lambda:particle(True))
        def curve_csv():
            click('#more')
            return download('#csv','csv')
        run('flow field CSV', curve_csv)
        def snapshot():
            if not page.locator('#snapshot-menu').is_visible():
                click('#more')
            return download('#snapshot-menu','png')
        run('snapshot PNG', snapshot)
        run('FEM comparison', compare)
        run('analytical benchmark', lambda:benchmark(0))
        run('archived FEM benchmark', lambda:benchmark(2))
        run('Case Study Lab and export', case_lab)
        run('variable inlet and export', inlet)
        run('spring pair', spring)
        run('Inertia Atlas particle groups', atlas)
        run('phone touch viewport', lambda:viewport(browser,390,844))
        run('tablet touch viewport', lambda:viewport(browser,820,1180))
    results['worker_errors'] = page.evaluate('() => window.__workerErrors')
    if args.engine == 'chromium':
        devtools = context.new_cdp_session(page)
        results['end_heap_usage'] = devtools.send('Runtime.getHeapUsage')
    context.close()
    browser.close()
Path(args.report).write_text(json.dumps(results, indent=2))
