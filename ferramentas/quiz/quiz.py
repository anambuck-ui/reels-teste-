#!/usr/bin/env python3
"""Formato novo (16/12/2026): QUIZ DO BPC, mito ou verdade com contagem regressiva, sem fala.
Fundo: tomadas da Dra. já gravadas, em tela cheia (diferente da tabela, que usa o círculo).
Cada rodada: a frase + 3, 2, 1 (tique) e depois MITO ou VERDADE (som) com o porquê em uma linha.
Uso: python3 quiz.py"""
import os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, '/home/claude/edicao/tabelas_3011')
import tabela as T

AQUI = os.path.dirname(os.path.abspath(__file__))
P = f'{AQUI}/placas'; os.makedirs(P, exist_ok=True); os.makedirs(f'{AQUI}/saida', exist_ok=True)
NAVY, AMARELO, BRANCO = T.NAVY, T.AMARELO, T.BRANCO
VERDE, VERMELHO = T.VERDE, T.VERMELHO
SR = 48000

INTRO, Q, R, FIM = 2.4, 2.7, 1.7, 2.6
PERGUNTAS = [
    ('O BPC paga 13º salário?', 'MITO', 'O BPC não tem 13º. Paga 12 vezes no ano.'),
    ('O BPC vai passar pra 70 anos?', 'MITO', 'Nenhuma lei foi votada. Continua 65 anos ou mais.'),
    ('Final 6 a 0 recebe o BPC de dezembro só em janeiro?', 'VERDADE', 'De 4 a 8 de janeiro, pelo calendário divulgado.'),
    ('Filho casado entra na conta da renda do BPC?', 'MITO', 'Filho casado, genro e nora ficam de fora.'),
    ('Quem nunca pagou o INSS pode receber o BPC?', 'VERDADE', 'Não precisa ter contribuído. Conta a idade e a renda.'),
]
TOMADAS = T.TOMADAS


def caixa_texto(im, linhas, y, tam, cor_fundo=NAVY + (240,), larg=940, fonte='Black', cor_txt=None):
    d = ImageDraw.Draw(im)
    f = T.fonte(fonte, tam)
    ls = []
    for l in linhas:
        ls += T.quebra(d, l, f, larg - 80)
    alt = int(tam * 1.2)
    h = alt * len(ls) + 60
    c = [(1080 - larg) / 2, y, (1080 + larg) / 2, y + h]
    T.sombra(im, c, 36)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(c, 36, fill=cor_fundo)
    for n, l in enumerate(ls):
        w = d.textlength(l, font=f)
        d.text(((1080 - w) / 2, y + 28 + n * alt), l, font=f, fill=cor_txt or BRANCO)
    return y + h


def etiqueta(im, texto, y, cor_txt=NAVY, cor=AMARELO, tam=44):
    d = ImageDraw.Draw(im)
    f = T.fonte('ExtraBold', tam)
    w = d.textlength(texto, font=f)
    c = [(1080 - w) / 2 - 36, y, (1080 + w) / 2 + 36, y + tam + 36]
    d.rounded_rectangle(c, (tam + 36) // 2, fill=cor + (255,))
    d.text(((1080 - w) / 2, y + 15), texto, font=f, fill=cor_txt)
    return c[3]


def contador(im, n, y=1330):
    d = ImageDraw.Draw(im)
    r = 110
    d.ellipse([540 - r, y - r, 540 + r, y + r], fill=(255, 255, 255, 235), outline=AMARELO + (255,), width=14)
    f = T.fonte('Black', 150)
    w = d.textlength(str(n), font=f)
    d.text((540 - w / 2, y - 98), str(n), font=f, fill=NAVY)


def placas():
    # abertura
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
    y = etiqueta(im, 'BPC LOAS', 760)
    y = caixa_texto(im, ['QUIZ DO BPC', '5 perguntas.', 'Quantas você acerta?'], y + 24, 92)
    T.faixa_siga(im, y + 40)
    im.save(f'{P}/intro.png')
    for i, (frase, ver, pq) in enumerate(PERGUNTAS, 1):
        for k in (3, 2, 1):
            im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
            y = etiqueta(im, f'{i} de 5 · MITO OU VERDADE?', 760, tam=40)
            caixa_texto(im, [frase], y + 24, 78)
            contador(im, k)
            im.save(f'{P}/q{i}_{k}.png')
        im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
        y = etiqueta(im, f'{i} de 5 · MITO OU VERDADE?', 760, tam=40)
        y = caixa_texto(im, [frase], y + 24, 78)
        cor = VERDE if ver == 'VERDADE' else VERMELHO
        y = caixa_texto(im, [ver ], y + 30, 104, cor_fundo=cor + (255,), larg=760, fonte='Black')
        caixa_texto(im, [pq], y + 30, 50, cor_fundo=(255, 255, 255, 238), larg=940, fonte='Bold', cor_txt=NAVY)
        # o porquê em letra azul: redesenha por cima
        im.save(f'{P}/r{i}.png')
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
    y = caixa_texto(im, ['Quantas você acertou?', 'Comenta aqui!'], 800, 90)
    y = etiqueta(im, 'Manda pra quem recebe o BPC', y + 40, tam=44)
    T.faixa_siga(im, y + 30)
    im.save(f'{P}/fim.png')


def tom(f, dur, vol, decai):
    t = np.arange(int(dur * SR)) / SR
    return vol * np.sin(2 * np.pi * f * t) * np.exp(-t / decai)


ESTILO = os.environ.get('ESTILO', 'baiao')


def audio(total, estilo=None):
    estilo = estilo or ESTILO
    mus = f'{AQUI}/trab_musica_{estilo}.wav'
    if estilo == 'baiao':
        subprocess.run(['python3', '/home/claude/edicao/simples/musica_baiao.py', f'{total + 1:.1f}', mus, 'baiao'], check=True, capture_output=True)
    else:
        subprocess.run(['python3', '/home/claude/edicao/simples/musica_opcoes.py', f'{total + 1:.1f}', mus, estilo], check=True, capture_output=True)
    sfx = np.zeros(int((total + 1) * SR))

    def poe(sig, t):
        a = int(t * SR); sfx[a:a + len(sig)] += sig[:len(sfx) - a]
    t = INTRO
    for frase, ver, pq in PERGUNTAS:
        for k in range(3):
            poe(tom(1500, 0.06, 0.35, 0.02), t + k * Q / 3)
        if ver == 'VERDADE':
            poe(tom(1318, 0.5, 0.4, 0.15) + np.pad(tom(1760, 0.38, 0.35, 0.15), (int(0.12 * SR), 0))[:int(0.5 * SR)], t + Q)
        else:
            poe(tom(180, 0.35, 0.45, 0.2) + tom(190, 0.35, 0.3, 0.2), t + Q)
        t += Q + R
    sfx = np.clip(sfx, -1, 1)
    with wave.open(f'{AQUI}/trab_sfx.wav', 'w') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((sfx * 32000).astype(np.int16).tobytes())
    out = f'{AQUI}/trab_audio_{estilo}.wav'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', mus, '-i', f'{AQUI}/trab_sfx.wav', '-filter_complex',
                    '[0:a]loudnorm=I=-24:TP=-6,aresample=48000[m];[1:a]aresample=48000,volume=1.0[s];[m][s]amix=inputs=2:normalize=0,alimiter=limit=0.9[a]',
                    '-map', '[a]', '-t', f'{total:.2f}', out], check=True)
    return out


def main():
    placas()
    total = INTRO + len(PERGUNTAS) * (Q + R) + FIM
    seq = [('intro', 0, INTRO)]
    t = INTRO
    for i in range(1, 6):
        for j, k in enumerate((3, 2, 1)):
            seq.append((f'q{i}_{k}', t + j * Q / 3, t + (j + 1) * Q / 3))
        seq.append((f'r{i}', t + Q, t + Q + R)); t += Q + R
    seq.append(('fim', t, total))
    aud = audio(total)
    # fundo: 6 tomadas de ~total/6 s, tela cheia, escurecidas
    n = 6; dur = total / n
    ordem = [0, 1, 2, 3, 0, 1]; desloc = [0, 0, 0, 0, 12, 12]
    ent = []
    for k in range(n):
        arq, ini = TOMADAS[ordem[k]]
        ent += ['-ss', str(ini + desloc[k]), '-t', f'{dur + 0.1:.2f}', '-i', arq]
    fc = ''.join(f'[{i}:v]setpts=PTS-STARTPTS,fps=30,trim=0:{dur:.3f}[t{i}];' for i in range(n))
    fc += ''.join(f'[t{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=0,'
    fc += ('zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,'
           'zscale=t=bt709:m=bt709:r=tv,format=yuv420p,scale=1080:1920,eq=brightness=-0.10:saturation=0.95[b0];')
    for k, (nm, a, b) in enumerate(seq):
        ent += ['-loop', '1', '-t', f'{total:.2f}', '-i', f'{P}/{nm}.png']
        fc += f"[b{k}][{n + k}:v]overlay=0:0:enable='between(t,{a:.3f},{b - 0.001:.3f})'[b{k + 1}];"
    fc = fc.rstrip(';')
    saida = f'{AQUI}/saida/quiz_bpc.mp4'
    cmd = (['ffmpeg', '-nostdin', '-v', 'error', '-y'] + ent + ['-i', aud, '-filter_complex', fc,
           '-map', f'[b{len(seq)}]', '-map', f'{n + len(seq)}:a', '-t', f'{total:.2f}', '-c:v', 'libx264', '-preset', 'veryfast',
           '-crf', '20', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', saida])
    subprocess.run(cmd, check=True)
    print('ok', saida, round(total, 1), 's')


if __name__ == '__main__':
    main()
