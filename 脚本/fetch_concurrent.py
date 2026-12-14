# -*- coding: utf-8 -*-
"""并发抓取 101-332 卷 — ThreadPoolExecutor + 代理。"""
import urllib.request, urllib.parse, ssl, os, time
from concurrent.futures import ThreadPoolExecutor, as_completed

PROXY = 'http://127.0.0.1:52955'
ctx = ssl._create_unverified_context()
ph = urllib.request.ProxyHandler({'https': PROXY})
opener = urllib.request.build_opener(ph, urllib.request.HTTPSHandler(context=ctx))

os.makedirs('wiki', exist_ok=True)

def fetch_one(vol):
    title = urllib.parse.quote('明史/卷%d' % vol)
    url = 'https://zh.wikisource.org/w/index.php?title=%s&action=raw' % title
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        data = opener.open(req, timeout=20).read().decode('utf-8')
        fp = 'wiki/%03d.txt' % vol
        if os.path.exists(fp) and os.path.getsize(fp) > 100:
            return vol, True, 'skip'
        with open(fp, 'w', encoding='utf-8') as f:
            f.write(data)
        return vol, True, 'ok'
    except Exception as e:
        return vol, False, repr(e)[:60]

# Volumes 101-332
VOLS = list(range(101, 333))
t0 = time.time()
ok_count = 0
fail_count = 0
with ThreadPoolExecutor(max_workers=6) as pool:
    futures = {pool.submit(fetch_one, v): v for v in VOLS}
    for fut in as_completed(futures):
        vol, success, info = fut.result()
        if success:
            ok_count += 1
        else:
            fail_count += 1
            if fail_count <= 5:
                print(f'  FAIL vol={vol}: {info}', flush=True)

elapsed = time.time() - t0
print(f'Done: ok={ok_count} fail={fail_count} elapsed={elapsed:.0f}s')
print(f'Total files: {sum(1 for f in os.listdir("wiki") if f.endswith(".txt"))}')
if fail_count:
    print(f'FAILED: see debug above')