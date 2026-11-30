#!/usr/bin/env python3
"""Monta o reel de 30/11 (prazo do Formulário de Impossibilidade prorrogado para 31/12/2027).
Corta por tempo de origem, encurta pausas, acelera, queima legenda (ASS) e placas (PNG).
Uso: python3 montar.py [so_plano]"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
TRAB = os.path.join(AQUI, 'trab')
SRC = '/mnt/user-data/uploads/20261130_102714.mp4'
FONTES = '/home/claude/edicao/fontes'
FPS = 30
VEL = 1.2
NAVY = (14, 32, 74)
AMARELO = (255, 198, 41)
BRANCO = (255, 255, 255)

# trechos mantidos (tempo de origem) e se levam zoom
MANTER = [(0.767, 11.03, 0), (21.57, 66.14, 1), (70.20, 95.55, 0)]
CORRIGE = {5: 'LOAS.', 8: 'BPC', 9: 'LOAS?', 86: 'CadÚnico', 99: 'impossibilidades,', 111: 'CRAS,', 114: 'CRAS',
           130: 'Pois', 131: 'é,', 35: 'BPC', 36: 'LOAS.', 91: 'pessoas', 92: 'que', 120: 'sistema.'}
DESTAQUE = {73, 74, 75, 76, 77, 39, 40, 41, 134, 135, 136, 139, 143, 144, 145, 146, 147, 149, 150, 151}


def q(t):
    return round(t * FPS) / FPS


def plano():
    P = json.load(open(f'{TRAB}/pk_102714.json'))['palavras']
    sil = json.load(open(f'{TRAB}/sil_102714.json'))['sil']
    # junta silêncios separados por menos de 0,12 s
    js = []
    for a, b in sil:
        if js and a - js[-1][1] < 0.12:
            js[-1][1] = b
        else:
            js.append([a, b])
    segs = []
    for s, e, z in MANTER:
        ini = s
        for a, b in js:
            if a > s and b < e and (b - a) > 0.45:
                c1, c2 = a + 0.15, b - 0.15
                segs.append((q(ini), q(c1), z))
                ini = c2
        segs.append((q(ini), q(e), z))
    segs = [(a, b, z) for a, b, z in segs if b - a > 0.05]
    acc = 0.0
    mapa = []
    for a, b, z in segs:
        mapa.append((a, b, acc))
        acc += b - a
    total = acc / VEL

    def saida(t):
        for a, b, ac in mapa:
            if t < a:
                return ac / VEL
            if a <= t <= b:
                return (ac + t - a) / VEL
        return total

    def dentro(t):
        return any(a - 0.05 <= t <= b + 0.05 for a, b, _ in mapa)

    palavras = []
    for i, p in enumerate(P):
        if dentro(p['i']):
            palavras.append({'k': i, 'p': CORRIGE.get(i, p['p']), 'i': saida(p['i']), 'u': saida(p['u'])})
    return segs, total, saida, palavras, P


def fonte(nome, tam):
    return ImageFont.truetype(f'{FONTES}/Montserrat-{nome}.ttf', tam)


def caixa_manchete(tag, linhas, arq, y_centro=1205, tam=88):
    """Modelo B: etiqueta amarela + caixa azul-marinho com letra branca grossa e palavra-chave amarela."""
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = fonte('Black', tam)
    ft = fonte('ExtraBold', 44)
    alt = int(tam * 1.16)
    larg = max(d.textlength(t, font=f) for t, _ in linhas)
    bw, bh = larg + 110, alt * len(linhas) + 70
    x0 = (1080 - bw) / 2
    y0 = y_centro - bh / 2
    # sombra
    d.rounded_rectangle([x0 + 6, y0 + 10, x0 + bw + 6, y0 + bh + 10], 36, fill=(0, 0, 0, 90))
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], 36, fill=NAVY + (242,))
    for n, (t, cor) in enumerate(linhas):
        w = d.textlength(t, font=f)
        d.text(((1080 - w) / 2, y0 + 30 + n * alt), t, font=f, fill=cor)
    if tag:
        tw = d.textlength(tag, font=ft)
        tx0 = (1080 - tw - 64) / 2
        ty0 = y0 - 74
        d.rounded_rectangle([tx0, ty0, tx0 + tw + 64, ty0 + 76], 22, fill=AMARELO)
        d.text((tx0 + 32, ty0 + 12), tag, font=ft, fill=NAVY)
    im.save(arq)


def placa(linhas, arq, y_centro=1190, rodape=None):
    """Cartela: caixa branca com título pequeno e número grande."""
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    medidas = []
    for t, nome, tam, cor in linhas:
        f = fonte(nome, tam)
        medidas.append((t, f, d.textlength(t, font=f), int(tam * 1.22), cor))
    fr = fonte('SemiBold', 38)
    larg = max(m[2] for m in medidas)
    if rodape:
        larg = max(larg, d.textlength(rodape, font=fr))
    bw = larg + 100
    bh = sum(m[3] for m in medidas) + 56 + (52 if rodape else 0)
    x0, y0 = (1080 - bw) / 2, y_centro - bh / 2
    d.rounded_rectangle([x0 + 6, y0 + 10, x0 + bw + 6, y0 + bh + 10], 34, fill=(0, 0, 0, 90))
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], 34, fill=NAVY + (244,))
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + 14], 7, fill=AMARELO)
    y = y0 + 34
    for t, f, w, h, cor in medidas:
        d.text(((1080 - w) / 2, y), t, font=f, fill=cor)
        y += h
    if rodape:
        w = d.textlength(rodape, font=fr)
        d.text(((1080 - w) / 2, y + 6), rodape, font=fr, fill=(214, 222, 240))
    im.save(arq)


def pilula(texto, botao, arq, y=250):
    """Faixa branca no alto: texto e um botão amarelo (Seguir / Compartilhar)."""
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f1 = fonte('ExtraBold', 44)
    f2 = fonte('ExtraBold', 40)
    w1 = d.textlength(texto, font=f1)
    w2 = d.textlength(botao, font=f2) + 56
    bw = w1 + w2 + 110
    x0 = (1080 - bw) / 2
    d.rounded_rectangle([x0 + 5, y + 8, x0 + bw + 5, y + 118], 55, fill=(0, 0, 0, 80))
    d.rounded_rectangle([x0, y, x0 + bw, y + 110], 55, fill=(255, 255, 255, 240))
    d.text((x0 + 40, y + 28), texto, font=f1, fill=NAVY)
    bx = x0 + 40 + w1 + 30
    d.rounded_rectangle([bx, y + 18, bx + w2, y + 92], 37, fill=AMARELO)
    d.text((bx + 28, y + 30), botao, font=f2, fill=NAVY)
    im.save(arq)


def ass_tempo(t):
    t = max(0, t)
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f'{h}:{m:02d}:{s:05.2f}'


def legenda(palavras, total, arq):
    grupos, cur = [], []
    for w in palavras:
        if cur:
            txt = ' '.join(x['p'] for x in cur)
            ant = cur[-1]
            quebra = (len(txt + ' ' + w['p']) > 16 or len(cur) >= 3 or w['i'] - ant['u'] > 0.42
                      or ant['p'][-1] in '.?!' or w['k'] != ant['k'] + 1)
            if ant['p'][-1] == ',' and len(cur) >= 2:
                quebra = True
            if quebra:
                grupos.append(cur); cur = []
        cur.append(w)
    if cur:
        grupos.append(cur)
    linhas = []
    for n, g in enumerate(grupos):
        ini = g[0]['i'] - 0.05
        fim = g[-1]['u'] + 0.38
        if n + 1 < len(grupos):
            prox = grupos[n + 1][0]['i'] - 0.05
            fim = prox if prox - g[-1]['u'] < 0.75 else min(fim, prox)
        fim = min(fim, total)
        partes = []
        for x in g:
            t = x['p']
            if x['k'] in DESTAQUE:
                t = '{\\c&H29C6FF&}' + t + '{\\c&HFFFFFF&}'
            partes.append(t)
        linhas.append((ini, fim, ' '.join(partes)))
    cab = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: L,Montserrat Black,88,&H00FFFFFF,&H00FFFFFF,&H00301A08,&H96000000,0,0,0,0,100,100,0,0,1,7,3,2,50,50,425,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    with open(arq, 'w') as f:
        f.write(cab)
        for a, b, t in linhas:
            f.write(f'Dialogue: 0,{ass_tempo(a)},{ass_tempo(b)},L,,0,0,0,,{t}\n')
    return linhas


def main():
    segs, total, saida, palavras, P = plano()
    print('segmentos', len(segs), 'duração final', round(total, 2))
    for a, b, z in segs:
        print(f'  {a:7.3f} -> {b:7.3f} ({b - a:5.2f}s) zoom={z}')
    print(' '.join(f"{w['p']}" for w in palavras))
    os.makedirs(f'{AQUI}/placas', exist_ok=True)
    os.makedirs(f'{AQUI}/saida', exist_ok=True)
    linhas = legenda(palavras, total, f'{AQUI}/legenda.ass')
    print('legendas', len(linhas))

    def t_pal(k, campo='i'):
        for w in palavras:
            if w['k'] == k:
                return w[campo]
        raise SystemExit(f'palavra {k} fora do corte')

    caixa_manchete('CADÚNICO', [('MAIS UMA', BRANCO), ('ALTERAÇÃO', AMARELO), ('NO BPC LOAS', BRANCO)], f'{AQUI}/placas/manchete.png')
    placa([('PRAZO ANTIGO', 'ExtraBold', 46, (214, 222, 240)), ('31/12/2026', 'Black', 104, BRANCO)], f'{AQUI}/placas/antigo.png')
    placa([('PRA QUEM USOU O', 'ExtraBold', 42, (214, 222, 240)), ('FORMULÁRIO DE', 'Black', 66, BRANCO), ('IMPOSSIBILIDADE', 'Black', 66, AMARELO)], f'{AQUI}/placas/formulario.png')
    placa([('NOVO PRAZO', 'ExtraBold', 50, AMARELO), ('31/12/2027', 'Black', 120, BRANCO)], f'{AQUI}/placas/novo.png',
          rodape='IN Conjunta MDS nº 2, de 03/11/2026')
    pilula('@anamarabuck', '+ Seguir', f'{AQUI}/placas/siga.png')
    pilula('Manda pra quem precisa', 'Enviar', f'{AQUI}/placas/compartilhe.png')

    placas = [
        ('manchete.png', 0.0, t_pal(9, 'u') + 0.45),
        ('siga.png', 1.8, t_pal(9, 'u') + 0.45),
        ('siga.png', t_pal(46) - 0.1, t_pal(61, 'u') + 0.5),
        ('antigo.png', t_pal(70) - 0.05, t_pal(84, 'u') + 0.35),
        ('formulario.png', t_pal(94) - 0.05, t_pal(99, 'u') + 0.9),
        ('novo.png', t_pal(139) - 0.05, t_pal(151, 'u') + 0.5),
        ('compartilhe.png', t_pal(152) - 0.05, t_pal(163, 'u') + 0.35),
        ('siga.png', t_pal(164), total),
    ]
    for n, a, b in placas:
        print(f'  placa {n:16s} {a:6.2f} -> {b:6.2f}')
    json.dump({'segs': segs, 'total': total, 'placas': placas}, open(f'{AQUI}/plano.json', 'w'))
    if len(sys.argv) > 1 and sys.argv[1] == 'so_plano':
        return

    # ---------- áudio
    fa = ''.join(f'[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.008,afade=t=out:st={max(0, b - a - 0.02):.3f}:d=0.02[a{i}];' for i, (a, b, z) in enumerate(segs))
    fa += ''.join(f'[a{i}]' for i in range(len(segs))) + f'concat=n={len(segs)}:v=0:a=1,highpass=f=70,atempo={VEL}[a]'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', SRC, '-filter_complex', fa, '-map', '[a]',
                    '-ar', '48000', '-c:a', 'pcm_s16le', f'{TRAB}/voz_pre.wav'], check=True)
    r = subprocess.run(['ffmpeg', '-nostdin', '-i', f'{TRAB}/voz_pre.wav', '-af',
                        'loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'], capture_output=True, text=True)
    m = json.loads(r.stderr[r.stderr.rfind('{'):r.stderr.rfind('}') + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample=48000")
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', f'{TRAB}/voz_pre.wav', '-af', af,
                    '-c:a', 'pcm_s16le', f'{TRAB}/voz.wav'], check=True)
    print('áudio ok (antes', m['input_i'], 'LUFS)')

    # ---------- vídeo
    fv = f'[0:v]split={len(segs)}' + ''.join(f'[s{i}]' for i in range(len(segs))) + ';'
    for i, (a, b, z) in enumerate(segs):
        zoom = ',scale=1160:2062:flags=bicubic,crop=1080:1920:40:52' if z else ''
        fv += f'[s{i}]trim={a}:{b},setpts=PTS-STARTPTS{zoom}[v{i}];'
    fv += ''.join(f'[v{i}]' for i in range(len(segs))) + f'concat=n={len(segs)}:v=1:a=0,'
    fv += ('zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,'
           'zscale=t=bt709:m=bt709:r=tv,format=yuv420p,'
           f'setpts=PTS/{VEL},fps={FPS},eq=saturation=1.06:contrast=1.03,'
           f"ass={AQUI}/legenda.ass:fontsdir={FONTES}[b0];")
    entradas = ['-i', SRC]
    for k, (n, a, b) in enumerate(placas):
        dur = b - a
        entradas += ['-loop', '1', '-framerate', str(FPS), '-t', f'{dur:.3f}', '-i', f'{AQUI}/placas/{n}']
        fv += (f'[{k + 1}:v]format=rgba,fade=t=in:st=0:d=0.18:alpha=1,fade=t=out:st={max(0, dur - 0.2):.3f}:d=0.2:alpha=1,'
               f'setpts=PTS+{a:.3f}/TB[p{k}];[b{k}][p{k}]overlay=0:0:eof_action=pass[b{k + 1}];')
    fv = fv.rstrip(';')
    ult = f'[b{len(placas)}]'
    cmd = (['ffmpeg', '-nostdin', '-v', 'error', '-stats', '-y'] + entradas + ['-i', f'{TRAB}/voz.wav', '-filter_complex', fv,
           '-map', ult, '-map', f'{len(placas) + 1}:a', '-t', f'{total:.3f}', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-maxrate', '7M', '-bufsize', '14M',
           '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
           '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', f'{AQUI}/saida/reel_3011.mp4'])
    subprocess.run(cmd, check=True)
    print('vídeo ok')


if __name__ == '__main__':
    main()
