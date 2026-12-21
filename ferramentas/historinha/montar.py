#!/usr/bin/env python3
"""Historinha da Dona Cida (EC 143), 17/12/2026: 7 cenas ilustradas com leve zoom, manchete no topo de cada cena
(padrão da casa: etiqueta BPC LOAS + caixa azul), sem áudio (a narração entra depois, no Creative Claw).
Tempos das cenas pelas frases da narração (42,6 s, voz Letícia, ElevenLabs v4)."""
import os, subprocess, sys
from PIL import Image, ImageDraw

sys.path.insert(0, '/home/claude/edicao/tabelas_3011')
import tabela as T

AQUI = os.path.dirname(os.path.abspath(__file__))
os.makedirs(f'{AQUI}/placas', exist_ok=True); os.makedirs(f'{AQUI}/saida', exist_ok=True)
NAVY, AMARELO, BRANCO = T.NAVY, T.AMARELO, T.BRANCO
TOTAL = 43.4
INICIOS = [0.0, 7.9, 12.9, 16.4, 28.0, 34.7, 38.9]
TITULOS = [
    [('A CONSTITUIÇÃO MUDOU', BRANCO), ('E O BPC MUDOU JUNTO', AMARELO)],
    [('ESSA HISTÓRIA PODE', BRANCO), ('SER A DA SUA CASA', AMARELO)],
    [('DEIXAR PRA DEPOIS', BRANCO), ('DO NATAL?', AMARELO)],
    [('CONTA SÓ DESDE O', BRANCO), ('PEDIDO NO INSS', AMARELO)],
    [('NA RENDA, SÓ SAI O QUE', BRANCO), ('A LEI PREVÊ', AMARELO)],
    [('CADÚNICO EM DIA', BRANCO), ('E PEDIDO FEITO', AMARELO)],
    [('DÚVIDA? PROCURE UM', BRANCO), ('ADVOGADO ESPECIALISTA', AMARELO)],
]


def placa(i):
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = T.fonte('ExtraBold', 40)
    w = d.textlength('BPC LOAS', font=f)
    d.rounded_rectangle([(1080 - w) / 2 - 34, 250, (1080 + w) / 2 + 34, 326], 38, fill=AMARELO + (255,))
    d.text(((1080 - w) / 2, 264), 'BPC LOAS', font=f, fill=NAVY)
    linhas = TITULOS[i]
    tam = 74
    fo = T.fonte('Black', tam)
    while max(d.textlength(t, font=fo) for t, _ in linhas) > 900:
        tam -= 2; fo = T.fonte('Black', tam)
    alt = int(tam * 1.18)
    c = [50, 344, 1030, 344 + 50 + alt * len(linhas)]
    T.sombra(im, c, 36)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(c, 36, fill=NAVY + (240,))
    for k, (t, cor) in enumerate(linhas):
        w = d.textlength(t, font=fo)
        d.text(((1080 - w) / 2, 366 + k * alt), t, font=fo, fill=cor)
    if i == 1:
        T.faixa_siga(im, c[3] + 30)
    im.save(f'{AQUI}/placas/t{i + 1}.png')


def main():
    for i in range(7):
        placa(i)
    fins = INICIOS[1:] + [TOTAL]
    ent, fc = [], ''
    for i in range(7):
        dur = fins[i] - INICIOS[i]
        n = int(dur * 30) + 2
        ent += ['-loop', '1', '-framerate', '30', '-t', f'{dur:.3f}', '-i', f'{AQUI}/cenas/{i + 1}.jpg']
        # leve zoom (Ken Burns): 1.00 -> 1.06, alternando o centro
        fc += (f"[{i}:v]scale=1080:1920,setsar=1,zoompan=z='1+0.06*on/{n}':d=1:x='iw/2-(iw/zoom/2)':"
               f"y='ih*{0.55 if i % 2 else 0.45}-(ih/zoom/2)':s=1080x1920:fps=30,trim=0:{dur:.3f},setpts=PTS-STARTPTS[c{i}];")
    fc += ''.join(f'[c{i}]' for i in range(7)) + 'concat=n=7:v=1:a=0,format=yuv420p[b0];'
    for i in range(7):
        ent += ['-loop', '1', '-t', f'{TOTAL:.2f}', '-i', f'{AQUI}/placas/t{i + 1}.png']
        a, b = INICIOS[i] + 0.15, fins[i] - 0.05
        fc += f"[b{i}][{7 + i}:v]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[b{i + 1}];"
    fc = fc.rstrip(';')
    saida = f'{AQUI}/saida/historinha_mudo.mp4'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y'] + ent + ['-f', 'lavfi', '-t', f'{TOTAL:.2f}', '-i', 'anullsrc=r=48000:cl=stereo',
                    '-filter_complex', fc, '-map', '[b7]', '-map', '14:a', '-t', f'{TOTAL:.2f}', '-c:v', 'libx264', '-preset', 'veryfast',
                    '-crf', '21', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-movflags', '+faststart', saida], check=True)
    print('ok', saida)


if __name__ == '__main__':
    main()
