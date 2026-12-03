#!/usr/bin/env python3
"""Editor genérico de reel falado: corta trechos (fora de ordem, se quiser), tira as pausas, acelera 1,2x,
põe legenda palavra a palavra (montar.py de 30/11), placas PNG e o tom do HDR.
Cada vídeo tem uma pasta com cfg.py, que define:
  SRC, DESTAQUE (índices em amarelo), MAPA (correção de palavras do ASR: {palavra_errada: certa}),
  VARS = {nome: {'manter': [(ini, fim, zoom)], 'placas': [(png, de, ate)], 'saida': 'arquivo.mp4'}},
  def fazer_placas(M, pasta): cria os PNGs em pasta/placas.
  'de' e 'ate': segundos de saída, ('i'|'u', índice_da_palavra, ajuste) ou 'fim'.
Uso: PYTHONPATH=/home/claude/edicao/reel_3011 python3 reel_kit.py <pasta> <nome> [so_plano]"""
import json, os, runpy, subprocess, sys
import montar as M

FPS = M.FPS; VEL = M.VEL


def q(t):
    return round(t * FPS) / FPS


def plano(trab, manter, tempos=None):
    P = json.load(open(f'{trab}/pk.json'))['palavras']
    for k, (ti, tu) in (tempos or {}).items():
        P[k] = dict(P[k], i=ti, u=tu)
    sil = json.load(open(f'{trab}/sil.json'))['sil']
    js = []
    for a, b in sil:
        if js and a - js[-1][1] < 0.12:
            js[-1][1] = b
        else:
            js.append([a, b])
    segs = []
    for item in manter:
        s, e, z = item[:3]
        corta_pausa = item[3] if len(item) > 3 else True
        ini = s
        for a, b in (js if corta_pausa else []):
            if a > s and b < e and (b - a) > 0.45:
                segs.append((q(ini), q(a + 0.15), z)); ini = b - 0.15
        segs.append((q(ini), q(e), z))
    segs = [(a, b, z) for a, b, z in segs if b - a > 0.05]
    acc = 0.0; mapa = []
    for a, b, z in segs:
        mapa.append((a, b, acc)); acc += b - a
    total = acc / VEL

    def saida(t):
        for a, b, ac in mapa:
            if a - 0.06 <= t <= b + 0.02:
                return (ac + min(max(t, a), b) - a) / VEL
        return None

    palavras = []
    for i, p in enumerate(P):
        si = saida(p['i'])
        if si is not None:
            su = saida(p['u'])
            palavras.append({'k': i, 'p': M.CORRIGE.get(i, p['p']), 'i': si, 'u': su if su is not None else si})
    palavras = [w for w in palavras if w['p']]
    palavras.sort(key=lambda w: w['i'])
    return segs, total, palavras


def silencios(src, trab):
    if os.path.exists(f'{trab}/sil.json'):
        return
    import re
    r = subprocess.run(['ffmpeg', '-nostdin', '-i', src, '-vn', '-af', 'silencedetect=noise=-32dB:d=0.2', '-f', 'null', '-'],
                       capture_output=True, text=True)
    a = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', r.stderr)]
    b = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', r.stderr)]
    json.dump({'sil': [list(p) for p in zip(a, b)]}, open(f'{trab}/sil.json', 'w'))


def main():
    pasta = os.path.abspath(sys.argv[1]); nome = sys.argv[2]
    C = runpy.run_path(f'{pasta}/cfg.py')
    trab = f'{pasta}/trab'
    M.SRC = C['SRC']
    M.DESTAQUE = set(C.get('DESTAQUE', set()))
    P = json.load(open(f'{trab}/pk.json'))['palavras']
    mp = C.get('MAPA', {})
    M.CORRIGE = {k: mp[p['p']] for k, p in enumerate(P) if p['p'] in mp}
    M.CORRIGE.update(C.get('CORRIGE_IDX', {}))
    silencios(M.SRC, trab)
    cfg = C['VARS'][nome]
    M.CORRIGE.update(cfg.get('corrige', {}))
    tempos = dict(C.get('TEMPOS', {}))
    tempos.update(cfg.get('tempos', {}))
    segs, total, palavras = plano(trab, cfg['manter'], tempos)
    print('segmentos', len(segs), 'duração final', round(total, 2))
    print(' '.join(w['p'] for w in palavras))
    ass = f'{trab}/legenda_{nome}.ass'
    M.legenda(palavras, total, ass)

    def tp(k, campo):
        for w in palavras:
            if w['k'] == k:
                return w[campo]
        raise SystemExit(f'palavra {k} fora do corte')

    def tempo(x):
        if x == 'fim':
            return total
        if isinstance(x, tuple):
            return tp(x[1], x[0]) + x[2]
        return x

    os.makedirs(f'{pasta}/placas', exist_ok=True)
    C['fazer_placas'](M, pasta)
    placas = [(n, tempo(a), min(tempo(b), total)) for n, a, b in cfg['placas']]
    for n, a, b in placas:
        print(f'  placa {n:18s} {a:6.2f} -> {b:6.2f}')
    if len(sys.argv) > 3 and sys.argv[3] == 'so_plano':
        return

    # emenda contínua (troca de zoom sem tirar áudio): sem fade, senão o volume afunda no meio da fala
    fa = ''
    for i, (a, b, z) in enumerate(segs):
        cola_antes = i > 0 and abs(a - segs[i - 1][1]) < 1e-3
        cola_depois = i < len(segs) - 1 and abs(segs[i + 1][0] - b) < 1e-3
        fa += f'[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS'
        fa += '' if cola_antes else ',afade=t=in:st=0:d=0.008'
        fa += '' if cola_depois else f',afade=t=out:st={max(0, b - a - 0.02):.3f}:d=0.02'
        fa += f'[a{i}];'
    fa += ''.join(f'[a{i}]' for i in range(len(segs))) + f'concat=n={len(segs)}:v=0:a=1,highpass=f=70,atempo={VEL}[a]'
    pre, voz = f'{trab}/voz_pre_{nome}.wav', f'{trab}/voz_{nome}.wav'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', M.SRC, '-filter_complex', fa, '-map', '[a]', '-ar', '48000', '-c:a', 'pcm_s16le', pre], check=True)
    r = subprocess.run(['ffmpeg', '-nostdin', '-i', pre, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'], capture_output=True, text=True)
    m = json.loads(r.stderr[r.stderr.rfind('{'):r.stderr.rfind('}') + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', pre, '-af', af, '-c:a', 'pcm_s16le', voz], check=True)

    entradas = []; fv = ''
    zoom_on = C.get('ZOOM', ',scale=1160:2062:flags=bicubic,crop=1080:1920:40:52')
    zoom_off = C.get('BASE', '')
    for i, (a, b, z) in enumerate(segs):
        entradas += ['-ss', f'{max(0, a - 1):.3f}', '-t', f'{b - a + 2:.3f}', '-i', M.SRC]
        zoom = zoom_on if z else zoom_off
        fv += f'[{i}:v]trim={a - max(0, a - 1):.3f}:{b - max(0, a - 1):.3f},setpts=PTS-STARTPTS{zoom}[v{i}];'
    n = len(segs)
    fv += ''.join(f'[v{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=0,'
    fv += ('zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,'
           'zscale=t=bt709:m=bt709:r=tv,format=yuv420p,'
           f'setpts=PTS/{VEL},fps={FPS},eq=saturation=1.06:contrast=1.03,ass={ass}:fontsdir={M.FONTES}[b0];')
    for k, (nm, a, b) in enumerate(placas):
        dur = b - a
        entradas += ['-loop', '1', '-framerate', str(FPS), '-t', f'{dur:.3f}', '-i', f'{pasta}/placas/{nm}']
        fv += (f'[{n + k}:v]format=rgba,fade=t=in:st=0:d=0.18:alpha=1,fade=t=out:st={max(0, dur - 0.2):.3f}:d=0.2:alpha=1,'
               f'setpts=PTS+{a:.3f}/TB[p{k}];[b{k}][p{k}]overlay=0:0:eof_action=pass[b{k + 1}];')
    fv = fv.rstrip(';')
    os.makedirs(f'{pasta}/saida', exist_ok=True)
    saida = f"{pasta}/saida/{cfg.get('saida', nome + '.mp4')}"
    cmd = (['ffmpeg', '-nostdin', '-v', 'error', '-y'] + entradas + ['-i', voz, '-filter_complex', fv,
           '-map', f'[b{len(placas)}]', '-map', f'{n + len(placas)}:a', '-t', f'{total:.3f}', '-c:v', 'libx264', '-preset', 'veryfast',
           '-crf', '22', '-maxrate', '7M', '-bufsize', '14M', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709',
           '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', saida])
    subprocess.run(cmd, check=True)
    print('vídeo ok', saida)


if __name__ == '__main__':
    main()
