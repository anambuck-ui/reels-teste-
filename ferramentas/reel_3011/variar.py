#!/usr/bin/env python3
"""Variações do reel de 30/11 (prazo do CadÚnico) para reel teste. Mesma gravação, outra ordem e outro tamanho.
Reaproveita as placas e a legenda do montar.py, mas aceita trechos fora de ordem.
Uso: python3 variar.py <nome> [so_plano]"""
import json, os, subprocess, sys
import montar as M

AQUI = M.AQUI; TRAB = M.TRAB; FPS = M.FPS; VEL = M.VEL
BRANCO, AMARELO = M.BRANCO, M.AMARELO
CINZA = (214, 222, 240)

VARS = {
    # "mudou de novo" na primeira frase, sem o "fica comigo" nem o pedido de seguir no meio
    'a': {'manter': [(70.20, 74.40, 0), (32.30, 55.30, 1), (75.18, 85.05, 0), (85.65, 91.62, 1)],
          'placas': [('manchete2.png', 0.0, ('u', 136, 0.45)), ('siga.png', 1.0, ('u', 136, 0.45)),
                     ('antigo.png', ('i', 70, -0.05), ('u', 84, 0.35)), ('formulario.png', ('i', 94, -0.05), ('u', 99, 0.7)),
                     ('novo.png', ('i', 139, -0.05), ('u', 151, 0.5)), ('compartilhe.png', ('i', 152, -0.05), 'fim')]},
    # só a notícia e o "compartilhe": quem é o público fica na placa
    'b': {'manter': [(70.20, 85.05, 0), (85.65, 91.62, 1)],
          'placas': [('manchete2.png', 0.0, ('u', 136, 0.45)), ('siga.png', 1.0, ('u', 136, 0.45)),
                     ('novo.png', ('i', 139, -0.05), ('u', 147, 0.25)), ('formulario2.png', ('i', 148, 0.12), ('i', 158, 0.0)),
                     ('compartilhe.png', ('i', 152, -0.05), 'fim')]},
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
    palavras.sort(key=lambda w: w['i'])
    return segs, total, palavras


def main():
    nome = sys.argv[1]
    cfg = VARS[nome]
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
    M.caixa_manchete('BPC LOAS', [('PRAZO DO', BRANCO), ('CADÚNICO', AMARELO), ('MUDOU DE NOVO', BRANCO)], f'{AQUI}/placas/manchete2.png')
    M.placa([('PRAZO ANTIGO', 'ExtraBold', 46, CINZA), ('31/12/2026', 'Black', 104, BRANCO)], f'{AQUI}/placas/antigo.png')
    M.placa([('PRA QUEM USOU O', 'ExtraBold', 42, CINZA), ('FORMULÁRIO DE', 'Black', 66, BRANCO), ('IMPOSSIBILIDADE', 'Black', 66, AMARELO)], f'{AQUI}/placas/formulario.png')
    M.placa([('VALE PRA QUEM USOU O', 'ExtraBold', 42, CINZA), ('FORMULÁRIO DE', 'Black', 66, BRANCO), ('IMPOSSIBILIDADE', 'Black', 66, AMARELO)],
            f'{AQUI}/placas/formulario2.png', rodape='ex.: idoso acamado, que não podia ir ao CRAS')
    M.placa([('NOVO PRAZO', 'ExtraBold', 50, AMARELO), ('31/12/2027', 'Black', 120, BRANCO)], f'{AQUI}/placas/novo.png',
            rodape='IN Conjunta MDS nº 2, de 03/11/2026')
    M.pilula('@anamarabuck', '+ Seguir', f'{AQUI}/placas/siga.png')
    M.pilula('Manda pra quem precisa', 'Enviar', f'{AQUI}/placas/compartilhe.png')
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
    saida = f'{AQUI}/saida/var_{nome}.mp4'
    cmd = (['ffmpeg', '-nostdin', '-v', 'error', '-y'] + entradas + ['-i', voz, '-filter_complex', fv,
           '-map', f'[b{len(placas)}]', '-map', f'{n + len(placas)}:a', '-t', f'{total:.3f}', '-c:v', 'libx264', '-preset', 'veryfast',
           '-crf', '22', '-maxrate', '7M', '-bufsize', '14M', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709',
           '-colorspace', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', saida])
    subprocess.run(cmd, check=True)
    print('vídeo ok', saida)


if __name__ == '__main__':
    main()
