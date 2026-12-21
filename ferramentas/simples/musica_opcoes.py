#!/usr/bin/env python3
"""Trilhas próprias (tudo sintetizado, sem direito autoral de terceiros), feitas em 16/12/2026 para o Quiz do BPC,
depois que a Dra. Ana não gostou do baião.
  piano   piano leve, calmo e alegre (Dó maior, I-V-vi-IV), 92 bpm
  quiz    pop de programa de perguntas: sintetizador dedilhado, bumbo e palma, 120 bpm
  violao  violão de nylon dedilhado (Karplus-Strong), acolhedor, 100 bpm
Uso: python3 musica_opcoes.py <segundos> <saida.wav> <piano|quiz|violao>"""
import sys, wave
import numpy as np

SR = 48000
rng = np.random.default_rng(7)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def env(n, a, tau):
    t = np.arange(n) / SR
    e = np.exp(-t / tau)
    k = max(1, int(a * SR))
    e[:k] *= np.linspace(0, 1, k)
    return e


def piano_nota(m, dur, vel=0.5):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m)
    s = sum(a * np.sin(2 * np.pi * f * h * t) * np.exp(-t * (1.2 + h * 0.9)) for h, a in [(1, 1), (2, .45), (3, .22), (4, .1), (5, .05)])
    return vel * s * env(n, 0.004, 1.4)


def ks(m, dur, vel=0.5, brilho=0.5):
    """Karplus-Strong: corda dedilhada."""
    n = int(dur * SR); p = int(SR / hz(m))
    buf = rng.uniform(-1, 1, p) * vel
    out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.996
    return out * env(n, 0.002, 2.0)


def pluck(m, dur, vel=0.4):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m)
    s = np.sign(np.sin(2 * np.pi * f * t)) * 0.3 + np.sin(2 * np.pi * f * t)
    return vel * s * env(n, 0.003, 0.12)


def bumbo(vel=0.9):
    n = int(0.25 * SR); t = np.arange(n) / SR
    f = 50 + 90 * np.exp(-t * 30)
    return vel * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14)


def palma(vel=0.35):
    n = int(0.15 * SR)
    r = rng.uniform(-1, 1, n)
    return vel * r * env(n, 0.001, 0.04)


def baixo_suave(m, dur, vel=0.35):
    n = int(dur * SR); t = np.arange(n) / SR
    return vel * np.sin(2 * np.pi * hz(m) * t) * env(n, 0.01, dur * 0.6)


ACORDES = {  # Dó maior: I V vi IV
    'C': [60, 64, 67, 72], 'G': [55, 59, 62, 67], 'Am': [57, 60, 64, 69], 'F': [53, 57, 60, 65]}
PROG = ['C', 'G', 'Am', 'F']


def gerar(seg, estilo):
    n = int(seg * SR) + SR
    mix = np.zeros(n)

    def poe(sig, t):
        a = int(t * SR)
        if a >= n: return
        b = min(n, a + len(sig)); mix[a:b] += sig[:b - a]

    if estilo == 'piano':
        bpm = 92; col = 60 / bpm / 2; comp = col * 8
        t = 0; k = 0
        while t < seg:
            ac = ACORDES[PROG[k % 4]]
            poe(baixo_suave(ac[0] - 12, comp, 0.3), t)
            padrao = [0, 1, 2, 3, 2, 1, 2, 3]
            for j, p in enumerate(padrao):
                poe(piano_nota(ac[p] + (12 if j in (3, 7) else 0), col * 3, 0.32), t + j * col)
            if k % 2 == 0:  # melodia simples a cada 2 compassos
                for j, d in enumerate([0, 2, 4]):
                    poe(piano_nota(ac[3] + 12 + [0, 2, 4][j] * 0, col * 2, 0.22), t + j * col * 2)
            t += comp; k += 1
    elif estilo == 'quiz':
        bpm = 120; sc = 60 / bpm / 4; comp = sc * 16
        t = 0; k = 0
        mel = [72, 76, 79, 76, 74, 77, 81, 77, 76, 79, 84, 79, 77, 81, 79, 76]
        while t < seg:
            ac = ACORDES[PROG[k % 4]]
            for b in range(4):
                poe(bumbo(0.6), t + b * 4 * sc)
                if b in (1, 3): poe(palma(0.25), t + b * 4 * sc)
            for j in range(16):
                if j % 2 == 0:
                    poe(pluck(ac[(j // 2) % 3] + 12, sc * 1.5, 0.12), t + j * sc)
            poe(baixo_suave(ac[0] - 12, comp * 0.9, 0.35), t)
            if k % 2 == 1:
                for j in range(0, 16, 4):
                    poe(pluck(mel[(k * 4 + j // 4) % len(mel)], sc * 3, 0.1), t + j * sc)
            t += comp; k += 1
    elif estilo == 'violao':
        bpm = 100; col = 60 / bpm / 2; comp = col * 8
        t = 0; k = 0
        while t < seg:
            ac = ACORDES[PROG[k % 4]]
            baixo = ac[0] - 12
            padrao = [baixo, ac[1], ac[2], ac[3], baixo + 7, ac[2], ac[3], ac[1]]
            for j, m in enumerate(padrao):
                poe(ks(m, col * 4, 0.45 if j in (0, 4) else 0.3), t + j * col)
            t += comp; k += 1
    else:
        raise SystemExit('estilo: piano, quiz ou violao')
    mix = mix[:int(seg * SR)]
    fi, fo = int(0.3 * SR), int(1.2 * SR)
    mix[:fi] *= np.linspace(0, 1, fi); mix[-fo:] *= np.linspace(1, 0, fo)
    mix *= 0.5 / (np.max(np.abs(mix)) + 1e-9)
    return mix


if __name__ == '__main__':
    seg = float(sys.argv[1]); saida = sys.argv[2]; estilo = sys.argv[3]
    y = gerar(seg, estilo)
    w = wave.open(saida, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((y * 32767).astype(np.int16).tobytes()); w.close()
    print('ok', saida, estilo, round(len(y) / SR, 2), 's')
