#!/usr/bin/env python3
"""Cartão de Natal da Buck Marin Advogados para os clientes (18/12/2026).
Foto: a do grupo, com a Dra. de vermelho e a de preto incluídas à esquerda (grupo_completo.jpg).
Saídas: saida/cartao_natal.jpg (1080x1350, estático) e saida/cartao_natal.mp4 (1080x1920, ~13 s, Noite Feliz em sinos).
Uso: python3 cartao.py [so_jpg]"""
import math, os, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
os.makedirs(f'{AQUI}/saida', exist_ok=True)
FON = '/home/claude/edicao/fontes'
NAVY = (11, 31, 80); NAVY2 = (6, 18, 52); OURO = (232, 199, 122); BRANCO = (255, 255, 255); CLARO = (183, 197, 232)
FOTO = Image.open(f'{AQUI}/grupo_completo.jpg').convert('RGB')
MSG = ['Obrigada por confiar a nós a sua história', 'em 2026. Que o seu Natal seja de paz,', 'saúde e família reunida.']
RODAPE = 'Ana Mara Buck · OAB/SP 144.691    Simone Fabiana Marin · OAB/SP 170.986'


def f(nome, tam):
    return ImageFont.truetype(f'{FON}/{nome}', tam)


def fundo(w, h, seed=3):
    """Azul-marinho com degradê e brilhos dourados parados."""
    y = np.linspace(0, 1, h)[:, None]
    base = np.array(NAVY)[None, None, :] * (1 - y[..., None] * 0.45) + np.array(NAVY2)[None, None, :] * (y[..., None] * 0.45)
    im = Image.fromarray(np.repeat(base, w, axis=1).astype(np.uint8))
    d = ImageDraw.Draw(im)
    rnd = random.Random(seed)
    for _ in range(int(w * h / 9000)):
        x, yy, r = rnd.randrange(w), rnd.randrange(h), rnd.choice([1, 1, 2, 2, 3])
        a = rnd.randint(60, 160)
        d.ellipse([x - r, yy - r, x + r, yy + r], fill=tuple(int(c * a / 255 + n * (1 - a / 255)) for c, n in zip(OURO, NAVY)))
    return im


def estrela(d, cx, cy, r, cor):
    pts = []
    for k in range(8):
        ang = k * math.pi / 4 - math.pi / 2
        rr = r if k % 2 == 0 else r * 0.28
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=cor)


def centro(d, y, txt, fonte, cor, w):
    tw = d.textlength(txt, font=fonte)
    d.text(((w - tw) / 2, y), txt, font=fonte, fill=cor)


def moldura_foto(larg, zoom=1.0):
    fw = larg
    fh = int(larg / (FOTO.width / FOTO.height))
    if zoom != 1.0:
        cw, ch = FOTO.width / zoom, FOTO.height / zoom
        x0, y0 = (FOTO.width - cw) / 2, (FOTO.height - ch) * 0.45
        src = FOTO.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch)))
    else:
        src = FOTO
    ft = src.resize((fw, fh), Image.LANCZOS)
    b = 12
    q = Image.new('RGBA', (fw + 2 * b, fh + 2 * b), (0, 0, 0, 0))
    dq = ImageDraw.Draw(q)
    dq.rounded_rectangle([0, 0, fw + 2 * b - 1, fh + 2 * b - 1], 22, fill=BRANCO + (255,))
    m = Image.new('L', (fw, fh), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, fw - 1, fh - 1], 14, fill=255)
    q.paste(ft, (b, b), m)
    return q


def cola_sombra(im, q, x, y):
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([x + 6, y + 14, x + q.width + 6, y + q.height + 14], 24, fill=(0, 0, 0, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    im.alpha_composite(sh); im.alpha_composite(q, (x, y))


def estatico():
    W, H = 1080, 1350
    im = fundo(W, H).convert('RGBA')
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([28, 28, W - 28, H - 28], 26, outline=OURO + (255,), width=3)
    for (x, y, r) in [(120, 120, 18), (960, 140, 14), (90, 1230, 12), (985, 1215, 18), (200, 210, 8), (880, 250, 9)]:
        estrela(d, x, y, r, OURO + (255,))
    centro(d, 70, 'Feliz Natal', f('GreatVibes.woff', 170), OURO + (255,), W)
    centro(d, 285, 'E UM 2027 DE MUITA PAZ', f('PlayfairDisplay.woff', 34), CLARO + (255,), W)
    q = moldura_foto(1000)
    cola_sombra(im, q, (W - q.width) // 2, 360)
    d = ImageDraw.Draw(im)
    y = 360 + q.height + 50
    for l in MSG:
        centro(d, y, l, f('PlayfairDisplay.woff', 38), BRANCO + (255,), W); y += 52
    centro(d, y + 20, 'Com carinho,', f('GreatVibes.woff', 66), OURO + (255,), W)
    centro(d, y + 105, 'Buck Marin Advogados', f('PlayfairDisplay-Bold.woff', 44), BRANCO + (255,), W)
    centro(d, H - 82, RODAPE, f('Montserrat-Medium.ttf', 21), CLARO + (255,), W)
    im.convert('RGB').save(f'{AQUI}/saida/cartao_natal.jpg', quality=95)
    print('ok cartao_natal.jpg', y)


# ---------- vídeo ----------
SR = 48000


def sino(m, dur, vel):
    n = int(dur * SR); t = np.arange(n) / SR; fr = 440 * 2 ** ((m - 69) / 12)
    s = (np.sin(2 * np.pi * fr * t) * np.exp(-t * 2.2) + 0.5 * np.sin(2 * np.pi * fr * 2.76 * t) * np.exp(-t * 5)
         + 0.25 * np.sin(2 * np.pi * fr * 5.4 * t) * np.exp(-t * 9))
    a = int(0.003 * SR); s[:a] *= np.linspace(0, 1, a)
    return vel * s


def piano(m, dur, vel):
    n = int(dur * SR); t = np.arange(n) / SR; fr = 440 * 2 ** ((m - 69) / 12)
    s = sum(a * np.sin(2 * np.pi * fr * h * t) * np.exp(-t * (1.0 + h * 0.8)) for h, a in [(1, 1), (2, .4), (3, .18)])
    a = int(0.005 * SR); s[:a] *= np.linspace(0, 1, a)
    return vel * s


def musica(total, arq):
    """Noite Feliz (Stille Nacht, Franz Gruber, 1818, domínio público), em sinos, com acordes de piano. 3/4, ~76 bpm."""
    b = 60 / 76
    mel = [(67, 1.5), (69, .5), (67, 1), (64, 3), (67, 1.5), (69, .5), (67, 1), (64, 3),
           (74, 2), (74, 1), (71, 3), (72, 2), (72, 1), (67, 3),
           (69, 2), (69, 1), (72, 1.5), (71, .5), (69, 1), (67, 1.5), (69, .5), (67, 1), (64, 3)]
    acordes = [(48, [60, 64, 67])] * 4 + [(43, [55, 59, 62])] * 2 + [(48, [60, 64, 67])] * 2 + [(53, [57, 60, 65])] * 2 + [(48, [60, 64, 67])] * 2
    y = np.zeros(int((total + 3) * SR))

    def poe(s, t):
        a = int(t * SR); e = min(len(y), a + len(s)); y[a:e] += s[:e - a]
    t = 0.6
    for m, dd in mel:
        if t > total: break
        poe(sino(m + 12, dd * b + 1.2, 0.22), t); t += dd * b
    t = 0.6
    for baixo, ac in acordes:
        if t > total: break
        poe(piano(baixo, 3 * b + 1, 0.18), t)
        for k, nn in enumerate(ac):
            poe(piano(nn, 3 * b, 0.07), t + b * (k * 0.33 + 1))
        t += 3 * b
    y = y[:int(total * SR)]
    fo = int(1.5 * SR); y[-fo:] *= np.linspace(1, 0, fo)
    y = y / (np.max(np.abs(y)) + 1e-9) * 0.6
    with wave.open(arq, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype(np.int16).tobytes())


def ease(x):
    x = min(max(x, 0), 1); return x * x * (3 - 2 * x)


def video():
    W, H, FPS, TOTAL = 1080, 1920, 30, 13.0
    base = fundo(W, H, seed=5).convert('RGBA')
    dd = ImageDraw.Draw(base)
    dd.rounded_rectangle([30, 30, W - 30, H - 30], 30, outline=OURO + (255,), width=3)
    titulo = Image.new('RGBA', (W, 330), (0, 0, 0, 0)); dt = ImageDraw.Draw(titulo)
    centro(dt, 10, 'Feliz Natal', f('GreatVibes.woff', 200), OURO + (255,), W)
    centro(dt, 260, 'E UM 2027 DE MUITA PAZ', f('PlayfairDisplay.woff', 40), CLARO + (255,), W)
    texto = Image.new('RGBA', (W, 520), (0, 0, 0, 0)); dx = ImageDraw.Draw(texto)
    yy = 0
    for l in MSG:
        centro(dx, yy, l, f('PlayfairDisplay.woff', 42), BRANCO + (255,), W); yy += 58
    centro(dx, yy + 30, 'Com carinho,', f('GreatVibes.woff', 80), OURO + (255,), W)
    centro(dx, yy + 130, 'Buck Marin Advogados', f('PlayfairDisplay-Bold.woff', 52), BRANCO + (255,), W)
    rod = Image.new('RGBA', (W, 40), (0, 0, 0, 0)); centro(ImageDraw.Draw(rod), 0, RODAPE, f('Montserrat-Medium.ttf', 21), CLARO + (255,), W)
    rnd = random.Random(9)
    flocos = [(rnd.uniform(0, W), rnd.uniform(-H, H), rnd.uniform(40, 110), rnd.choice([2, 3, 3, 4, 5]), rnd.uniform(0, 6.28)) for _ in range(140)]
    estrelas = [(110, 150, 20), (970, 170, 16), (95, 1780, 14), (985, 1760, 20), (190, 250, 9), (890, 300, 10)]
    trab = f'{AQUI}/trab_frames'; os.makedirs(trab, exist_ok=True)
    for fr in range(int(TOTAL * FPS)):
        t = fr / FPS
        im = base.copy(); d = ImageDraw.Draw(im)
        for (x, y0, v, r, ph) in flocos:
            y = (y0 + v * t) % (H + 40) - 20
            xx = x + 14 * math.sin(t * 1.3 + ph)
            d.ellipse([xx - r, y - r, xx + r, y + r], fill=(255, 255, 255, 150))
        for (x, y, r) in estrelas:
            k = 0.75 + 0.25 * math.sin(t * 3 + x)
            estrela(d, x, y, r * k, OURO + (255,))
        # título: entra de 0,3 a 1,6 s
        a = ease((t - 0.3) / 1.3)
        if a > 0:
            tt = titulo.copy(); tt.putalpha(tt.split()[3].point(lambda v: int(v * a)))
            im.alpha_composite(tt, (0, int(230 + 30 * (1 - a))))
        # foto: entra de 1,8 a 3,0 s, com zoom lento
        a = ease((t - 1.8) / 1.2)
        if a > 0:
            q = moldura_foto(960, zoom=1.0 + 0.10 * (t - 1.8) / (TOTAL - 1.8))
            q.putalpha(q.split()[3].point(lambda v: int(v * a)))
            cola_sombra(im, q, (W - q.width) // 2, int(640 + 40 * (1 - a)))
        # mensagem: de 4,5 a 5,8 s
        a = ease((t - 4.5) / 1.3)
        if a > 0:
            tx = texto.copy(); tx.putalpha(tx.split()[3].point(lambda v: int(v * a)))
            im.alpha_composite(tx, (0, int(1210 + 25 * (1 - a))))
            rr = rod.copy(); rr.putalpha(rr.split()[3].point(lambda v: int(v * a)))
            im.alpha_composite(rr, (0, H - 110))
        # fade de entrada e saída
        k = min(1, t / 0.4, (TOTAL - t) / 0.6)
        if k < 1:
            im = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), im, max(k, 0))
        im.convert('RGB').save(f'{trab}/{fr:04d}.jpg', quality=90)
    mus = f'{AQUI}/trab_musica.wav'; musica(TOTAL, mus)
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{trab}/%04d.jpg', '-i', mus,
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                    '-shortest', '-movflags', '+faststart', f'{AQUI}/saida/cartao_natal.mp4'], check=True)
    print('ok cartao_natal.mp4')


if __name__ == '__main__':
    estatico()
    if not (len(sys.argv) > 1 and sys.argv[1] == 'so_jpg'):
        video()
