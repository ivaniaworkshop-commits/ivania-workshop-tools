"""Local Chromium smoke test; HTML loaded in memory, not over public HTTPS.
Requires Python Playwright and a Chromium executable (CHROMIUM_PATH optional).
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os, json, csv, io
root=Path(__file__).resolve().parents[1]
html=(root/'calculadoras/precios/index.html').read_text(encoding='utf-8')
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
    page.set_content(html)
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
    page.set_content((root/'index.html').read_text(encoding='utf-8'))
    check('catalog link present',page.get_by_role('link',name='Abrir calculadora').get_attribute('href')=='calculadoras/precios/')
    version=b.version;b.close()
print(json.dumps({'engine':'Chromium '+version,'mode':'set_content, local','passed':len(checks),'total':len(checks),'checks':checks},ensure_ascii=False,indent=2))
