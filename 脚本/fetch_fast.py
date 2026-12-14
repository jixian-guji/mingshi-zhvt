# -*- coding: utf-8 -*-
"""快速抓取剩余 232 卷 — 单次请求，无重试，最小开销。"""
import urllib.request, urllib.parse, ssl, os, time

PROXY_HOST = '127.0.0.1'
PROXY_PORT = 52955
ctx = ssl._create_unverified_context()
ph = urllib.request.ProxyHandler({
    'https': 'http://%s:%d' % (PROXY_HOST, PROXY_PORT),
})
opener = urllib.request.build_opener(ph, urllib.request.HTTPSHandler(context=ctx))

TOTAL = 332
START = 101  # 从101开始，已有100个
END = 332

os.makedirs('wiki', exist_ok=True)
ok = fail = 0
t0 = time.time()
for v in range(START, END + 1):
    title = urllib.parse.quote('明史/卷%d' % v)
    url = 'https://zh.wikisource.org/w/index.php?title=%s&action=raw' % title
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        data = opener.open(req, timeout=30).read().decode('utf-8')
        open('wiki/%03d.txt' % v, 'w', encoding='utf-8').write(data)
        ok += 1
    except Exception as e:
        fail += 1
        print('FAIL', v, repr(e)[:60], flush=True)
    if v % 20 == 0:
        print('%d/%d ok=%d fail=%d %.0fs' % (v, END, ok, fail, time.time()-t0), flush=True)
    time.sleep(0.2)

print('done ok=%d fail=%d %.0fs' % (ok, fail, time.time()-t0), flush=True)
if fail:
    print('FAILED:', fail, flush=True)