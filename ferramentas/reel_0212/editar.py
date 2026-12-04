#!/usr/bin/env python3
"""Reel de 02/12 (prazo de análise do BPC de 45 pra 90 dias em 2027). Corta o trecho dos atrasados (sem fonte) e o "corre".
Uso: PYTHONPATH=/home/claude/edicao/reel_3011 python3 editar.py r [so_plano]"""
import json, os, subprocess, sys
import montar as M

FPS = M.FPS; VEL = M.VEL
BRANCO, AMARELO = M.BRANCO, M.AMARELO
CINZA = (214, 222, 240)

M.SRC = '/mnt/user-data/uploads/20261201_111827.mp4'
AQUI = '/home/claude/edicao/reel_0212'; TRAB = AQUI + '/trab'
M.DESTAQUE = {2, 4, 8, 11, 77, 79, 81, 95, 96, 138, 139, 181, 185}
_P = json.load(open(TRAB + '/pk_102714.json'))['palavras']
_MAPA = {'Bi': 'bio', 'BP': 'BPC', 'Celoas': 'LOAS', 'altera?': 'alteração?', 'Tem': 'tem', 'janeiro.': 'janeiro', 'De': 'de'}
M.CORRIGE = {k: _MAPA[p['p']] for k, p in enumerate(_P) if p['p'] in _MAPA}
VARS = {
    'r': {'manter': [(2.00, 10.70, 0), (10.95, 25.98, 1), (26.40, 34.62, 0), (38.36, 70.95, 1), (73.58, 83.05, 0), (110.95, 120.35, 1)],
          'placas': [('manchete.png', 0.0, ('u', 13, 0.45)), ('siga.png', 1.6, ('u', 55, 0.4)),
                     ('hoje.png', ('i', 89, -0.05), ('u', 114, 0.3)), ('novo.png', ('i', 127, -0.05), ('u', 139, 0.6)),
                     ('compartilhe.png', ('i', 181, -0.05), 'fim'), ('exigencia.png', ('i', 181, -0.05), 'fim')]},
    # 02/12 21h30: cortes revistos no volume do áudio (antes alguns caíam no meio da palavra).
    # "vigor a partir": emenda no fechamento do p de "partir" (34.68 / 38.70), sem repetir o "a".
    'r2': {'manter': [(1.90, 10.59, 0), (11.01, 25.90, 1), (26.40, 34.68, 0), (38.70, 71.06, 1), (73.575, 83.05, 0), (110.95, 120.35, 1)],
           'corrige': {67: 'vigor a'},
          'placas': [('manchete.png', 0.0, ('u', 13, 0.45)), ('siga.png', 1.6, ('u', 55, 0.4)),
                     ('hoje.png', ('i', 89, -0.05), ('u', 114, 0.3)), ('novo.png', ('i', 127, -0.05), ('u', 139, 0.6)),
                     ('compartilhe.png', ('i', 181, -0.05), 'fim'), ('exigencia.png', ('i', 181, -0.05), 'fim')]},
    # 04/12: variação radical pra reel teste (o reel funcionou): ~22 s, sem a abertura e sem a apresentação;
    # começa direto no "O INSS hoje tem um prazo de 45 dias", depois o 90 dias e o pedido pra salvar.
    'curta': {'manter': [(47.40, 59.80, 0), (73.575, 83.05, 1), (110.95, 120.35, 0)],
              'corrige': {87: 'O', 105: 'LOAS.', 127: 'A'},
              'placas': [('manchete.png', 0.0, ('i', 95, -0.12)), ('siga.png', 0.3, ('u', 105, 0.2)),
                         ('hoje.png', ('i', 95, -0.05), ('u', 105, 0.3)), ('novo.png', ('i', 127, -0.05), ('u', 139, 0.6)),
                         ('compartilhe.png', ('i', 181, -0.05), 'fim'), ('exigencia.png', ('i', 181, -0.05), 'fim')]},
}


def q(t):
    return round(t * FPS) / FPS


def plano(manter):
    P = json.load(open(f'{TRAB}/pk_102714.json'))['palavras']
    sil = json.load(open(f'{TRAB}/sil_102714.json'))['sil']
    js = []
    for a, b in sil:
        if js and a - js[-1][1] < 0.12:
            js[-1][1] = b
        else:
            js.append([a, b])
    segs = []
    for s, e, z in manter:
        ini = s
        for a, b in js:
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


def main():
    nome = sys.argv[1]
    cfg = VARS[nome]
    M.CORRIGE.update(cfg.get('corrige', {}))
    segs, total, palavras = plano(cfg['manter'])
    print('segmentos', len(segs), 'duração final', round(total, 2))
    print(' '.join(w['p'] for w in palavras))
    ass = f'{AQUI}/legenda_{nome}.ass'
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

    os.makedirs(f'{AQUI}/placas', exist_ok=True)
    from PIL import ImageFont, Image, ImageDraw
    linhas = [('PRAZO DO INSS', BRANCO), ('DE 45 PRA 90 DIAS', AMARELO), ('EM 2027', BRANCO)]
    tam = 88
    d = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    while max(d.textlength(t, font=ImageFont.truetype(M.FONTES + '/Montserrat-Black.ttf', tam)) for t, _ in linhas) + 110 > 1010:
        tam -= 2
    M.caixa_manchete('BPC LOAS', linhas, f'{AQUI}/placas/manchete.png', y_centro=1185, tam=tam)
    M.placa([('HOJE O PRAZO É DE', 'ExtraBold', 46, CINZA), ('45 DIAS', 'Black', 124, BRANCO)], f'{AQUI}/placas/hoje.png')
    M.placa([('A PARTIR DE JANEIRO DE 2027', 'ExtraBold', 44, AMARELO), ('90 DIAS', 'Black', 124, BRANCO)], f'{AQUI}/placas/novo.png',
            rodape='anunciado pelo INSS; ainda depende de norma')
    M.placa([('E UMA REGRA QUE JÁ VALE', 'ExtraBold', 42, AMARELO), ('CARTA DE EXIGÊNCIA:', 'Black', 66, BRANCO),
             ('30 DIAS PRA ENTREGAR', 'Black', 66, BRANCO), ('OS DOCUMENTOS', 'Black', 66, BRANCO)], f'{AQUI}/placas/exigencia.png',
            rodape='senão o pedido é encerrado')
    M.pilula('@anamarabuck', '+ Seguir', f'{AQUI}/placas/siga.png')
    M.pilula('Manda pra quem vai pedir', 'Enviar', f'{AQUI}/placas/compartilhe.png')
    placas = [(n, tempo(a), min(tempo(b), total)) for n, a, b in cfg['placas']]
    for n, a, b in placas:
        print(f'  placa {n:16s} {a:6.2f} -> {b:6.2f}')
    if len(sys.argv) > 2 and sys.argv[2] == 'so_plano':
        return

    fa = ''.join(f'[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.008,afade=t=out:st={max(0, b - a - 0.02):.3f}:d=0.02[a{i}];' for i, (a, b, z) in enumerate(segs))
    fa += ''.join(f'[a{i}]' for i in range(len(segs))) + f'concat=n={len(segs)}:v=0:a=1,highpass=f=70,atempo={VEL}[a]'
    pre, voz = f'{TRAB}/voz_pre_{nome}.wav', f'{TRAB}/voz_{nome}.wav'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', M.SRC, '-filter_complex', fa, '-map', '[a]', '-ar', '48000', '-c:a', 'pcm_s16le', pre], check=True)
    r = subprocess.run(['ffmpeg', '-nostdin', '-i', pre, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'], capture_output=True, text=True)
    m = json.loads(r.stderr[r.stderr.rfind('{'):r.stderr.rfind('}') + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', pre, '-af', af, '-c:a', 'pcm_s16le', voz], check=True)

    # cada trecho é lido direto da origem (busca rápida), porque a ordem não é a da gravação
    entradas = []; fv = ''
    for i, (a, b, z) in enumerate(segs):
        entradas += ['-ss', f'{max(0, a - 1):.3f}', '-t', f'{b - a + 2:.3f}', '-i', M.SRC]
        zoom = ',scale=1160:2062:flags=bicubic,crop=1080:1920:40:52' if z else ''
        fv += f'[{i}:v]trim={a - max(0, a - 1):.3f}:{b - max(0, a - 1):.3f},setpts=PTS-STARTPTS{zoom}[v{i}];'
    n = len(segs)
    fv += ''.join(f'[v{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=0,'
    fv += ('zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,'
           'zscale=t=bt709:m=bt709:r=tv,format=yuv420p,'
           f'setpts=PTS/{VEL},fps={FPS},eq=saturation=1.06:contrast=1.03,ass={ass}:fontsdir={M.FONTES}[b0];')
    for k, (nm, a, b) in enumerate(placas):
        dur = b - a
        entradas += ['-loop', '1', '-framerate', str(FPS), '-t', f'{dur:.3f}', '-i', f'{AQUI}/placas/{nm}']
        fv += (f'[{n + k}:v]format=rgba,fade=t=in:st=0:d=0.18:alpha=1,fade=t=out:st={max(0, dur - 0.2):.3f}:d=0.2:alpha=1,'
               f'setpts=PTS+{a:.3f}/TB[p{k}];[b{k}][p{k}]overlay=0:0:eof_action=pass[b{k + 1}];')
    fv = fv.rstrip(';')
    saida = {'r': f'{AQUI}/saida/reel_0212.mp4', 'r2': f'{AQUI}/saida/reel_0212_v2.mp4'}.get(nome, f'{AQUI}/saida/var_{nome}.mp4')
    cmd = (['ffmpeg', '-nostdin', '-v', 'error', '-y'] + entradas + ['-i', voz, '-filter_complex', fv,
           '-map', f'[b{len(placas)}]', '-map', f'{n + len(placas)}:a', '-t', f'{total:.3f}', '-c:v', 'libx264', '-preset', 'veryfast',
           '-crf', '22', '-maxrate', '7M', '-bufsize', '14M', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709',
           '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', saida])
    subprocess.run(cmd, check=True)
    print('vídeo ok', saida)


if __name__ == '__main__':
    main()
