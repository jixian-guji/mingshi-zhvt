# -*- coding: utf-8 -*-
"""抓取维基文库《明史》332卷原始 wikitext。

使用本地代理 (127.0.0.1:52955) 绕过维基限速。
"""
import urllib.request, urllib.parse, ssl, os, time, sys

PROXY_HOST = '127.0.0.1'
PROXY_PORT = 52955

ctx = ssl._create_unverified_context()

proxy_handler = urllib.request.ProxyHandler({
    'http': 'http://%s:%d' % (PROXY_HOST, PROXY_PORT),
    'https': 'http://%s:%d' % (PROXY_HOST, PROXY_PORT),
})
https_handler = urllib.request.HTTPSHandler(context=ctx)
opener = urllib.request.build_opener(proxy_handler, https_handler)

TOTAL = 332

def raw(vol):
    title = urllib.parse.quote('明史/卷%d' % vol)
    url = 'https://zh.wikisource.org/w/index.php?title=%s&action=raw' % title
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    return opener.open(req, timeout=60).read().decode('utf-8')

os.makedirs('wiki', exist_ok=True)
ok = fail = skip = 0
fails = []
t0 = time.time()
for v in range(1, TOTAL + 1):
    fp = 'wiki/%03d.txt' % v
    got = False
    for attempt in range(6):
        try:
            t = raw(v)
            open(fp, 'w', encoding='utf-8').write(t)
            ok += 1
            got = True
            break
        except Exception as e:
            if attempt == 5:
                fail += 1
                fails.append(v)
                print('FAIL', v, repr(e)[:80], flush=True)
            time.sleep(2 * (attempt + 1))
    if v % 10 == 0:
        print('progress %d/%d ok=%d fail=%d %.0fs' % (v, TOTAL, ok, fail, time.time() - t0), flush=True)
print('done ok=%d fail=%d skip=%d time=%.0fs' % (ok, fail, skip, time.time() - t0), flush=True)
if fails:
    print('FAILED VOLS:', fails, flush=True)