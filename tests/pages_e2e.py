"""Public HTTPS test of approved Pages bytes and original Chromium scenarios."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os, json, csv, io, hashlib, subprocess, datetime
root=Path(__file__).resolve().parents[1]
BASE = 'https://ivaniaworkshop-commits.github.io/ivania-workshop-tools/'
approved = subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()
expected = {name: (root / name).read_bytes() for name in ('index.html','calculadoras/precios/index.html')}
digests = {}
def verify_response(response, url, path):
    check(path+' HTTP 200',response is not None and response.status == 200)
    check(path+' HTTPS exact URL',response.url == url)
    check(path+' HTML content type','text/html' in response.headers.get('content-type',''))
    body = response.body()
    check(path+' approved byte identity',body == expected[path])
    digests[path] = hashlib.sha256(body).hexdigest()
checks=[]
def check(name, condition):
    assert condition, name
    checks.append(name)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True)
    page=b.new_page(viewport={'width':390,'height':844},accept_downloads=True)
    errors=[];requests=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.on('request',lambda r: requests.append(r.url))
    page.set_default_timeout(10000)
    page.set_default_navigation_timeout(30000)
    verify_response(page.goto(BASE,wait_until='load'),BASE,'index.html')
    link=page.get_by_role('link',name='Abrir calculadora')
    check('catalog link present',link.get_attribute('href')=='calculadoras/precios/')
    with page.expect_navigation(wait_until='load') as nav:
        link.click()
    verify_response(nav.value,BASE+'calculadoras/precios/','calculadoras/precios/index.html')
    requests.clear()
    def val(id):return page.locator('#'+id).inner_text()
    check('base profit renders',val('base')=='$20,000.00')
    check('default scenario renders',val('next')=='$19,770.00')
    check('hourly rate renders',val('rate')=='$342.26/h')
    check('mobile no horizontal document overflow',page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
    page.get_by_role('button',name='Precio +1%',exact=True).click()
    check('increase preset',val('next')=='$21,000.00')
    page.get_by_role('button',name='Descuento 10%',exact=True).click()
    check('discount preset',val('next')=='$10,000.00')
    check('discount threshold', '33.33%' in val('threshold') and '1,334' in val('threshold'))
    page.locator('#p').fill('0')
    check('invalid input hides results and blocks export',page.locator('#priceout').is_hidden() and page.locator('#export').is_disabled() and bool(val('err')))
    page.locator('#reset').click()
    check('reset restores scenario',val('next')=='$19,770.00')
    page.locator('#reserve').fill('100')
    check('invalid reserve blocks export',page.locator('#hourout').is_hidden() and page.locator('#csv').is_disabled())
    page.locator('#reserve').fill('30')
    with page.expect_download(timeout=5000) as d:page.locator('#export').click()
    payload=json.loads(Path(d.value.path()).read_text())
    check('JSON download and payload',payload['pricing']['b']['profit']==19770 and payload['currency']=='MXN' and payload['inputDecimals']['p']=='100' and payload['version']=='RIO_PRICING_R002')
    with page.expect_download(timeout=5000) as d:page.locator('#csv').click()
    rows=dict(csv.reader(io.StringIO(Path(d.value.path()).read_text())))
    check('CSV download and payload',float(rows['pricing.b.profit'])==19770)
    page.locator('#currency').select_option('EUR')
    check('currency switch', val('base') == page.evaluate("(20000).toLocaleString('es-MX',{style:'currency',currency:'EUR',maximumFractionDigits:2})"))
    page.evaluate('window.print = () => {window.__printInvoked = true}')
    page.locator('#print').click()
    check('print handler calls browser API',page.evaluate('window.__printInvoked === true'))
    for id,value in [('p','1.2'),('q','3'),('c','1'),('f','0.6'),('d','0'),('v','0')]:page.locator('#'+id).fill(value)
    check('exact decimal point of equilibrium visible',page.locator('#comparison tr').last.locator('td').nth(1).inner_text()=='3')
    check('no JS errors',not errors)
    check('no HTTP requests during calculator interactions',not [u for u in requests if u.startswith(('http://','https://'))])
    page.set_viewport_size({'width':1280,'height':900})
    check('desktop no horizontal document overflow',page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
    version=b.version;b.close()
check('complete suite',len(checks)==27)
print(json.dumps({'schema':'IW_PAGES_E2E_RECEIPT/1','commit':approved,'suite_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'provider':os.environ.get('IW_CI_PROVIDER','local'),'timestamp_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'engine':'Chromium '+version,'mode':'public HTTPS, TLS verification enabled','url':BASE,'html_sha256':digests,'passed':len(checks),'total':28,'checks':checks},ensure_ascii=False,indent=2))
