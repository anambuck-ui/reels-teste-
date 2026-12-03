"""Para cada corte manual (início e fim de cada trecho do 'manter'), mostra o volume em volta e sugere
o ponto mais silencioso entre a palavra que fica e a que sai."""
import json, runpy, sys
sys.path.insert(0, '/home/claude/edicao')
from auditar_cortes import energia, db_em
import numpy as np

ALVO = -40.0

def vale(db, lo, hi, perto):
    a, b = int(lo / 0.005), int(hi / 0.005)
    seg = db[a:b]
    m = seg.min()
    cand = [a + k for k, v in enumerate(seg) if v <= m + 2.0]
    k = min(cand, key=lambda f: abs(f * 0.005 - perto))
    return round(k * 0.005 + 0.0025, 3), float(db[k])

def inicio(s, P, db):
    e0 = db_em(db, s - 0.015, s + 0.015)
    prim = [p for p in P if p['i'] >= s - 0.12]
    w = prim[0] if prim else None
    ant = [p for p in P if w and p['u'] <= w['i'] + 0.02 and p is not w]
    wp = ant[-1] if ant else None
    lo = max(s - 0.30, (wp['u'] - 0.06) if wp else s - 0.30)
    hi = min(s + 0.30, (w['i'] + 0.06) if w else s + 0.30)
    if hi - lo < 0.03:
        lo, hi = s - 0.10, s + 0.10
    t, e = vale(db, lo, hi, (w['i'] - 0.04) if w else s)
    return e0, t, e, (wp['p'] if wp else ''), (w['p'] if w else '')

def fim(t0, P, db):
    e0 = db_em(db, t0 - 0.015, t0 + 0.015)
    ult = [p for p in P if p['i'] < t0 - 0.03]
    w = ult[-1] if ult else None
    prox = [p for p in P if w and p['i'] >= w['u'] - 0.02 and p is not w]
    wn = prox[0] if prox else None
    lo = max(t0 - 0.30, (w['u'] - 0.06) if w else t0 - 0.30)
    hi = min(t0 + 0.30, (wn['i'] + 0.06) if wn else t0 + 0.30)
    if hi - lo < 0.03:
        lo, hi = t0 - 0.10, t0 + 0.10
    t, e = vale(db, lo, hi, (w['u'] + 0.04) if w else t0)
    return e0, t, e, (w['p'] if w else ''), (wn['p'] if wn else '')

def relatorio(nome, src, P, manter):
    db = energia(src)
    print(f'\n=== {nome}')
    for k, item in enumerate(manter):
        s, e = item[0], item[1]
        for qual, t0, f in (('ini', s, inicio), ('fim', e, fim)):
            e0, t, en, a, b = f(t0, P, db)
            marca = '!!' if e0 > ALVO else '  '
            if e0 > ALVO:
                ctx = ' '.join(f"{p['p']}[{p['i']:.2f}-{p['u']:.2f}]" for p in P if t0 - 0.6 < p['u'] and p['i'] < t0 + 0.6)
                print(f'{marca} trecho {k} {qual} {t0:7.2f} ({e0:5.1f} dB) -> {t:7.3f} ({en:5.1f} dB)  [{a} | {b}]   {ctx}')

if __name__ == '__main__':
    pass
