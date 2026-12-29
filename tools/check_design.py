#!/usr/bin/env python3
"""사이트 디자인 검사. 절차는 DESIGN.md. 준비: pip install playwright && playwright install chromium

  python3 tools/check_design.py [캡처 폴더]      문제가 있으면 종료 코드 1
"""
import os, sys, tempfile
from playwright.sync_api import sync_playwright
B = 'http://127.0.0.1:8123/'
OUT = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(prefix='snaplab-design-')
os.makedirs(OUT, exist_ok=True)
bad = []
def report(where, r):
    if r['low'] or r['o'] or r['w'][0] > r['w'][1]: bad.append((where, r))
AUD='''()=>{const o=[];const p=c=>{const m=c.match(/[\\d.]+/g).map(Number);return m.length<4?[...m.slice(0,3),1]:m};
const lin=v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4};const L=c=>.2126*lin(c[0])+.7152*lin(c[1])+.0722*lin(c[2]);
const mix=(a,b)=>[0,1,2].map(i=>a[3]*a[i]+(1-a[3])*b[i]);
const bg=e=>{const s=[];for(;e;e=e.parentElement){const c=p(getComputedStyle(e).backgroundColor);if(c[3]>0){s.push(c);if(c[3]==1)break}}let r=[255,255,255];for(const c of s.reverse())r=mix(c,r);return r};
let mn=99;const seen={};
document.querySelectorAll('body *').forEach(e=>{if(!e.checkVisibility()||![...e.childNodes].some(n=>n.nodeType==3&&n.textContent.trim()))return;
const b=bg(e),f=mix(p(getComputedStyle(e).color),b);let a=L(f),c=L(b);const r=(Math.max(a,c)+.05)/(Math.min(a,c)+.05);if(r<mn)mn=r;if(r<4.5)seen[e.className+'|'+e.textContent.slice(0,20)]=r.toFixed(2);
if(e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!='inline')o.push('overflow '+e.className+' '+e.textContent.slice(0,20))});
document.querySelectorAll('a,button,summary').forEach(e=>{if(!e.checkVisibility()||e.closest('p'))return;let h=e.getBoundingClientRect().height;if(e.classList.contains('get'))h+=12;if(h<43.5)o.push('hit '+h+' '+e.textContent.slice(0,20))});
return {minContrast:mn.toFixed(2),low:seen,o,w:[document.documentElement.scrollWidth,innerWidth]}}'''
with sync_playwright() as pw:
    b=pw.chromium.launch()
    for name,w,h,sch,lang in [('d',1280,860,'light','ko-KR'),('dd',1280,860,'dark','ko-KR'),('m',390,844,'light','ko-KR'),('md',390,844,'dark','en-US'),('t',820,1100,'light','en-US'),('s',320,640,'light','ko-KR')]:
        c=b.new_context(viewport={'width':w,'height':h},color_scheme=sch,locale=lang); pg=c.new_page()
        pg.on('console',lambda m:bad.append((name, m.text[:200])) if m.type == 'error' else None); pg.on('pageerror',lambda e:bad.append((name, str(e))))
        pg.goto(B); pg.wait_for_timeout(900)
        for t in ('kids','tools','games'):
            pg.click(f'#seg [data-c={t}]'); pg.wait_for_timeout(250)
            report(name + ' ' + t, pg.evaluate(AUD))
            pg.evaluate("document.querySelectorAll('img').forEach(i=>i.loading='eager')"); pg.wait_for_timeout(400)
            if t=='kids': pg.screenshot(path=f'{OUT}/{name}.png',full_page=True)
            else: pg.locator('#apps').screenshot(path=f'{OUT}/{name}_{t}.png')
        for i,k in (('hanjaroot',0),('polygon-punch',0)):
            pg.goto(B+'#'+i); pg.reload(); pg.wait_for_timeout(900); report(name + ' ' + i, pg.evaluate(AUD));
            if not pg.evaluate("document.querySelector('#sheet').open"): bad.append((name, '시트가 열리지 않음 ' + i))
            pg.screenshot(path=f'{OUT}/{name}_{i}.png')
        pg.keyboard.press('Escape'); pg.wait_for_timeout(500); 
        if pg.evaluate("document.querySelector('#sheet').open"): bad.append((name, 'Esc 로 시트가 닫히지 않음'))
        for path in ('sayloop/', 'polygon-punch/', 'privacy.html', 'sayloop/privacy.html'):
            pg.goto(B + path); pg.evaluate("document.querySelectorAll('img').forEach(i=>i.loading='eager')"); pg.wait_for_timeout(900)
            report(name + ' ' + path, pg.evaluate(AUD)); pg.screenshot(path=f"{OUT}/{name}_{path.strip('/').replace('/', '-')}.png", full_page=True)
        c.close()
    b.close()
print('캡처:', OUT)
for x in bad: print('문제:', x)
print('통과' if not bad else f'{len(bad)}건')
sys.exit(bool(bad))
