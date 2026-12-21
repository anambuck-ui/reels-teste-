#!/usr/bin/env python3
"""Auditoria dos cortes de um reel falado: em cada emenda (fim de um trecho e começo do seguinte),
mede o volume do áudio original bem no ponto do corte e vê se alguma palavra (pela transcrição) ficou
partida. Corte dentro da fala = palavra comida.
Uso: PYTHONPATH=/home/claude/edicao/reel_3011:/home/claude/edicao python3 auditar_cortes.py <video> [<video> ...]
  <video> = kit:<pasta>:<nome>   (vídeos do reel_kit.py)
          | prazo                (reel_0212/editar.py, nome 'r')"""
import json, os, runpy, subprocess, sys
import numpy as np

LIMIAR = -38.0      # dB: acima disso, o ponto do corte está dentro da fala
JANELA = 0.015      # s: olha 15 ms de cada lado do ponto


def energia(src, cache={}):
    if src in cache:
        return cache[src]
    r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', src, '-vn', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'],
                       capture_output=True, check=True)
    x = np.frombuffer(r.stdout, dtype=np.int16).astype(np.float64) / 32768
    w = 80  # 5 ms
    n = len(x) // w
    rms = np.sqrt(np.mean(x[:n * w].reshape(n, w) ** 2, axis=1))
    db = 20 * np.log10(rms + 1e-9)
    cache[src] = db
    return db


def db_em(db, t0, t1):
    a, b = max(0, int(t0 / 0.005)), max(int(t0 / 0.005) + 1, int(t1 / 0.005))
    return float(db[a:b].max())


def carregar(spec):
    """Devolve (src, palavras_da_origem, segs, vel)."""
    if spec.startswith('prazo'):
        sys.path.insert(0, '/home/claude/edicao/reel_0212')
        import editar as E
        segs, total, _ = E.plano(E.VARS[spec.split(':')[1] if ':' in spec else 'r']['manter'])
        P = json.load(open(f'{E.TRAB}/pk_102714.json'))['palavras']
        return E.M.SRC, P, segs, E.VEL
    _, pasta, nome = spec.split(':')
    import reel_kit as K
    C = runpy.run_path(f'{pasta}/cfg.py')
    trab = f'{pasta}/trab'
    K.silencios(C['SRC'], trab)
    segs, total, _ = K.plano(trab, C['VARS'][nome]['manter'])
    P = json.load(open(f'{trab}/pk.json'))['palavras']
    return C['SRC'], P, segs, K.VEL


def palavras_perto(P, t, lado):
    """A palavra que está sendo cortada no ponto t (se houver) e as vizinhas."""
    dentro = [p for p in P if p['i'] + 0.03 < t < p['u'] - 0.03]
    antes = [p for p in P if p['u'] <= t + 0.03]
    depois = [p for p in P if p['i'] >= t - 0.03]
    return dentro, (antes[-1]['p'] if antes else ''), (depois[0]['p'] if depois else '')


def auditar(spec):
    src, P, segs, vel = carregar(spec)
    db = energia(src)
    print(f'\n=== {spec}  ({len(segs)} trechos, {sum(b - a for a, b, z in segs) / vel:.1f} s)')
    acc = 0.0
    problemas = 0
    for k, (a, b, z) in enumerate(segs):
        t_saida_ini = acc / vel
        acc += b - a
        t_saida_fim = acc / vel
        # começo do trecho
        e_ini = db_em(db, a, a + JANELA)
        d_ini, ant_ini, dep_ini = palavras_perto(P, a, 'ini')
        # fim do trecho
        e_fim = db_em(db, b - JANELA, b)
        d_fim, ant_fim, dep_fim = palavras_perto(P, b, 'fim')
        for qual, t, e, dentro, ant, dep, ts in (('começo', a, e_ini, d_ini, ant_ini, dep_ini, t_saida_ini),
                                                 ('fim', b, e_fim, d_fim, ant_fim, dep_fim, t_saida_fim)):
            if (k == 0 and qual == 'começo') or (k == len(segs) - 1 and qual == 'fim'):
                pass
            ruim = e > LIMIAR or dentro
            if ruim:
                problemas += 1
                pal = '/'.join(p['p'] for p in dentro)
                print(f'  ! {qual:6s} do trecho {k:2d}  origem {t:7.2f}s  no vídeo {ts:6.2f}s  volume {e:5.1f} dB'
                      f'  {"PALAVRA PARTIDA: " + pal if pal else ""}  [{ant} | {dep}]')
    print(f'  -> {problemas} pontos suspeitos')
    return problemas


if __name__ == '__main__':
    for spec in sys.argv[1:]:
        auditar(spec)
