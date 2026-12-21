#!/usr/bin/env python3
"""Formato novo (17/12/2026): CHECKLIST QUE VAI MARCANDO, sem fala.
"Já recebe o BPC? 6 cuidados após a Emenda 143" (versão de 17/12, 17h30: quadros maiores, 6 itens): cada item entra e ganha um ✓ (com um "plim").
Fundo: tomadas da Dra. em tela cheia (como o quiz). Trilha: piano leve (musica_opcoes.py).
Uso: python3 checklist.py"""
import os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, '/home/claude/edicao/tabelas_3011')
import tabela as T

AQUI = os.path.dirname(os.path.abspath(__file__))
P = f'{AQUI}/placas'; os.makedirs(P, exist_ok=True); os.makedirs(f'{AQUI}/saida', exist_ok=True)
NAVY, AMARELO, BRANCO, VERDE = T.NAVY, T.AMARELO, T.BRANCO, T.VERDE
SR = 48000
ESTILO = os.environ.get('ESTILO', 'piano')
VISUAL = os.environ.get('VISUAL', 'branco')   # branco (1ª versão), escuro ou amarelo
CARD = {'branco': ((255, 255, 255, 240), NAVY, (60, 70, 100)), 'escuro': (NAVY + (238,), BRANCO, AMARELO), 'amarelo': (AMARELO + (250,), NAVY, NAVY)}[VISUAL]

INTRO, ITEM, FIM = 2.4, 2.4, 3.0
MARCA = 1.1                                   # o ✓ entra 1,1 s depois do item
ITENS = [
    ('CadÚnico atualizado', 'Mudou endereço, renda ou quem mora junto? Atualize no CRAS.'),
    ('Renda declarada certinha', 'Na conta, só desconta o que a lei prevê.'),
    ('Biometria em dia', 'Vale a da identidade nova, da CNH ou do título.'),
    ('Carta do INSS? Responda', 'A defesa tem prazo de 30 dias depois do aviso.'),
    ('Saque o benefício', 'Mais de 60 dias sem sacar pode suspender o pagamento.'),
    ('Alguém foi trabalhar?', 'O salário entra na conta da renda. Atualize o CadÚnico.'),
]
TOMADAS = T.TOMADAS
Y0, PASSO = 440, 186


def cabecalho(im):
    d = ImageDraw.Draw(im)
    # etiqueta
    f = T.fonte('ExtraBold', 40)
    txt = 'BPC LOAS'
    w = d.textlength(txt, font=f)
    d.rounded_rectangle([(1080 - w) / 2 - 34, 140, (1080 + w) / 2 + 34, 140 + 76], 38, fill=AMARELO + (255,))
    d.text(((1080 - w) / 2, 154), txt, font=f, fill=NAVY)
    # caixa do título
    c = [40, 236, 1040, 236 + 176]
    T.sombra(im, c, 36)
    d = ImageDraw.Draw(im)
    cab = (BRANCO + (245,), NAVY, (200, 40, 40)) if VISUAL == 'amarelo' else (NAVY + (242,), BRANCO, AMARELO)
    d.rounded_rectangle(c, 36, fill=cab[0])
    for k, (linha, cor, tam) in enumerate([('Já recebe o BPC?', cab[1], 66), ('6 cuidados após a Emenda 143', cab[2], 56)]):
        fo = T.fonte('Black', tam)
        w = d.textlength(linha, font=fo)
        d.text(((1080 - w) / 2, 254 + k * 76), linha, font=fo, fill=cor)


def item(im, i, marcado):
    tit, sub = ITENS[i]
    d = ImageDraw.Draw(im)
    y = Y0 + i * PASSO
    c = [40, y, 1040, y + 174]
    T.sombra(im, c, 28)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(c, 28, fill=CARD[0])
    # caixinha do ✓
    bx = [66, y + 37, 166, y + 137]
    if marcado:
        d.rounded_rectangle(bx, 18, fill=VERDE + (255,))
        d.line([(86, y + 88), (110, y + 114), (150, y + 60)], fill=(255, 255, 255), width=14, joint='curve')
    else:
        d.rounded_rectangle(bx, 18, outline=CARD[1] + (255,), width=6)
    f1 = T.fonte('Black', 50)
    d.text((192, y + 16), f'{i + 1}. {tit}', font=f1, fill=CARD[1])
    f2 = T.fonte('Bold', 37)
    linhas = T.quebra(d, sub, f2, 820)
    for k, l in enumerate(linhas[:2]):
        d.text((192, y + 82 + k * 40), l, font=f2, fill=CARD[2])


def placas():
    seq = []
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); cabecalho(im)
    T.faixa_siga(im, 440)
    im.save(f'{P}/intro.png'); seq.append(('intro', 0, INTRO))
    t = INTRO
    for i in range(len(ITENS)):
        for marcado in (False, True):
            im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); cabecalho(im)
            for j in range(i):
                item(im, j, True)
            item(im, i, marcado)
            nome = f'i{i}_{int(marcado)}'
            im.save(f'{P}/{nome}.png')
            seq.append((nome, t + (MARCA if marcado else 0), t + (ITEM if marcado else MARCA)))
        t += ITEM
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); cabecalho(im)
    for j in range(len(ITENS)):
        item(im, j, True)
    y = Y0 + len(ITENS) * PASSO + 10
    d = ImageDraw.Draw(im)
    f = T.fonte('ExtraBold', 42)
    txt = 'Manda pra quem recebe o BPC'
    w = d.textlength(txt, font=f)
    d.rounded_rectangle([(1080 - w) / 2 - 36, y, (1080 + w) / 2 + 36, y + 78], 39, fill=AMARELO + (255,))
    d.text(((1080 - w) / 2, y + 15), txt, font=f, fill=NAVY)
    im.save(f'{P}/fim.png'); seq.append(('fim', t, t + FIM))
    return seq, t + FIM


def tom(f, dur, vol, decai):
    tt = np.arange(int(dur * SR)) / SR
    return vol * np.sin(2 * np.pi * f * tt) * np.exp(-tt / decai)


def audio(total):
    mus = f'{AQUI}/trab_musica_{ESTILO}.wav'
    if ESTILO == 'nenhuma':
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'anullsrc=r=48000:cl=mono', '-t', f'{total + 1:.1f}', mus], check=True)
    else:
      subprocess.run(['python3', '/home/claude/edicao/simples/musica_opcoes.py', f'{total + 1:.1f}', mus, ESTILO], check=True, capture_output=True)
    sfx = np.zeros(int((total + 1) * SR))

    def poe(sig, t):
        a = int(t * SR); sfx[a:a + len(sig)] += sig[:len(sfx) - a]
    for i in range(len(ITENS)):
        t = INTRO + i * ITEM
        poe(tom(660, 0.12, 0.18, 0.05), t)                                   # entrada do item, suave
        ding = tom(1318, 0.5, 0.35, 0.15); ding[int(0.1 * SR):] += tom(1760, 0.4, 0.3, 0.15)
        poe(ding, t + MARCA)                                                # o ✓
    sfx = np.clip(sfx, -1, 1)
    with wave.open(f'{AQUI}/trab_sfx.wav', 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((sfx * 32000).astype(np.int16).tobytes())
    out = f'{AQUI}/trab_audio_{ESTILO}.wav'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', mus, '-i', f'{AQUI}/trab_sfx.wav', '-filter_complex',
                    ('[0:a]volume=0[m]' if ESTILO == 'nenhuma' else '[0:a]loudnorm=I=-24:TP=-6,aresample=48000[m]') + ';[1:a]aresample=48000[s];[m][s]amix=inputs=2:normalize=0,alimiter=limit=0.9[a]',
                    '-map', '[a]', '-t', f'{total:.2f}', out], check=True)
    return out


def main():
    seq, total = placas()
    if len(sys.argv) > 1 and sys.argv[1] == 'so_png':
        print(seq); return
    aud = audio(total)
    n = 4; dur = total / n
    ordem = [2, 0, 3, 1]
    ent = []
    for k in range(n):
        arq, ini = TOMADAS[ordem[k]]
        ent += ['-ss', str(ini + 4), '-t', f'{dur + 0.1:.2f}', '-i', arq]
    fc = ''.join(f'[{i}:v]setpts=PTS-STARTPTS,fps=30,trim=0:{dur:.3f}[t{i}];' for i in range(n))
    fc += ''.join(f'[t{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=0,'
    fc += ('zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,'
           'zscale=t=bt709:m=bt709:r=tv,format=yuv420p,scale=1080:1920,eq=brightness=-0.10:saturation=0.95[b0];')
    for k, (nm, a, b) in enumerate(seq):
        ent += ['-loop', '1', '-t', f'{total:.2f}', '-i', f'{P}/{nm}.png']
        fc += f"[b{k}][{n + k}:v]overlay=0:0:enable='between(t,{a:.3f},{b - 0.001:.3f})'[b{k + 1}];"
    fc = fc.rstrip(';')
    saida = f'{AQUI}/saida/checklist6_{VISUAL}_{ESTILO}.mp4'
    cmd = (['ffmpeg', '-nostdin', '-v', 'error', '-y'] + ent + ['-i', aud, '-filter_complex', fc,
           '-map', f'[b{len(seq)}]', '-map', f'{n + len(seq)}:a', '-t', f'{total:.2f}', '-c:v', 'libx264', '-preset', 'veryfast',
           '-crf', '20', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', saida])
    subprocess.run(cmd, check=True)
    print('ok', saida, round(total, 1), 's')


if __name__ == '__main__':
    main()
