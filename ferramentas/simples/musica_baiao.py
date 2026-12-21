#!/usr/bin/env python3
"""Baião animado (trilha própria, tudo sintetizado: sem direito autoral de terceiros).
Refeito em 30/11/2026 a partir da análise do áudio do reel "Corta ou não corta o BPC" (14/11):
116 bpm, zabumba no 1 e no "a" do 1 de cada compasso, triângulo em semicolcheias com o aberto
no contratempo do 2, baixo em Sol (G, G, C, G, F...) e a melodia em sol mixolídio.

Uso: python3 musica_baiao.py <segundos> <saida.wav> [baiao]
Depois: ffmpeg -i saida.wav -af loudnorm=I=-24:TP=-6 ... (o Nygard achou alto em -15)."""
import sys, wave
import numpy as np

SR = 48000
BPM = 116
S = 60 / BPM / 4            # semicolcheia


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def env_ad(n, ataque, tau):
    t = np.arange(n) / SR
    e = np.exp(-t / tau)
    a = int(ataque * SR)
    if a > 0:
        e[:a] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(a) / a)
    return e


def baixo(m, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = hz(m)
    y = np.sin(2 * np.pi * f * t) + 0.33 * np.sin(2 * np.pi * 2 * f * t)
    e = np.exp(-4.89 * t)
    a = int(0.004 * SR)
    e[:a] *= np.linspace(0, 1, a)
    r = int(0.02 * SR)
    e[-r:] *= np.linspace(1, 0, r)
    return y * e


def zabumba():
    n = int(0.30 * SR)
    t = np.arange(n) / SR
    f = 60 + 26 * np.exp(-t / 0.05)                 # 86 -> 60 Hz
    fase = 2 * np.pi * np.cumsum(f) / SR
    e = np.where(t < 0.09, 1.0, np.exp(-(t - 0.09) / 0.05))
    a = int(0.002 * SR)
    e[:a] *= np.linspace(0, 1, a)
    rng = np.random.default_rng(3)
    clique = rng.normal(0, 1, n) * np.exp(-t / 0.004) * 0.12
    k = np.ones(24) / 24
    clique = np.convolve(clique, k, mode='same')
    return np.sin(fase) * e + clique


def triangulo(nivel_db, tau):
    n = int(0.28 * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for f, a in ((4200, 1.0), (6350, 0.8), (8900, 0.45), (11400, 0.2)):
        y += a * np.sin(2 * np.pi * f * t + f) * np.exp(-t / (tau * (4200 / f) ** 0.3))
    rng = np.random.default_rng(int(abs(nivel_db) * 10) + 1)
    ru = rng.normal(0, 1, n) * np.exp(-t / 0.002) * 0.6
    ru = np.diff(ru, prepend=0)
    a = int(0.0008 * SR)
    y[:a] *= np.linspace(0, 1, a)
    return (y + ru) * 10 ** (nivel_db / 20)


HARM = (1, 0.5, 0.38, 0.19, 0.2, 0.15, 0.07, 0.08, 0.06)


def sanfona(m, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = hz(m)
    y = np.zeros(n)
    for h, a in enumerate(HARM, 1):
        if h * f < 16000:
            y += a * np.sin(2 * np.pi * h * f * t + 0.3 * h)
    y += 0.2 * np.sin(2 * np.pi * (f / 2) * t)       # palheta uma oitava abaixo, baixinha
    e = np.exp(-t / 0.30)
    a = int(0.035 * SR)
    e[:a] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(a) / a)
    r = int(0.03 * SR)
    e[-r:] *= np.linspace(1, 0, r)
    return y * e


G5, F5, E5, D5, A5, B5, C6 = 79, 77, 76, 74, 81, 83, 84
# (passo dentro do ciclo de 16, nota, duração em passos)
MELODIA = [
    [(0, G5, 2), (2, G5, 1), (3, F5, 1), (4, E5, 2), (6, D5, 2), (8, E5, 1), (9, F5, 1), (10, G5, 2), (12, D5, 2), (14, D5, 2)],
    [(0, B5, 1), (1, B5, 1), (2, A5, 1), (3, G5, 1), (4, F5, 2), (6, G5, 2), (8, A5, 2), (10, G5, 1), (11, F5, 1), (12, E5, 2), (14, E5, 2)],
    [(0, C6, 1), (1, C6, 1), (2, C6, 1), (3, B5, 1), (4, A5, 2), (6, G5, 2), (8, A5, 1), (9, B5, 1), (10, C6, 1), (11, C6, 1), (12, G5, 2), (14, G5, 2)],
    [(0, F5, 2), (2, G5, 1), (3, A5, 1), (4, G5, 2), (6, F5, 2), (8, E5, 2), (10, D5, 1), (11, E5, 1), (12, G5, 2), (14, G5, 2)],
    [(0, A5, 2), (2, A5, 1), (3, G5, 1), (4, F5, 1), (5, E5, 1), (6, F5, 2), (8, A5, 2), (10, G5, 1), (11, F5, 1), (12, E5, 2), (14, D5, 2)],
]
ACORDES = ['G', 'G', 'C', 'G', 'F']
BAIXOS = {'G': (43, 50, 55), 'C': (48, 55, 60), 'F': (41, 48, 53)}
TRI_DB = (-7, -11, -5, -10, -6, -10, 0, -8)
TRI_TAU = (0.030, 0.018, 0.030, 0.018, 0.030, 0.018, 0.060, 0.018)
G_BAIXO, G_ZAB, G_LEAD, G_TRI = 1.0, 0.72, 0.285, 0.17


def gerar(seg):
    n = int(seg * SR)
    partes = {k: np.zeros(n + SR) for k in ('baixo', 'zab', 'lead', 'tri')}

    def poe(nome, y, t0):
        i = int(round(t0 * SR))
        if i >= n:
            return
        partes[nome][i:i + len(y)] += y[:len(partes[nome]) - i]

    passos = int(np.ceil(seg / S)) + 1
    zb = zabumba()
    for k in range(passos):
        t0 = k * S
        ciclo, pos = divmod(k, 16)
        ac = ACORDES[ciclo % len(ACORDES)]
        raiz, quinta, oitava = BAIXOS[ac]
        p8 = pos % 8
        if p8 in (0, 3):
            poe('zab', zb, t0)
        if pos in (0, 3):
            poe('baixo', baixo(raiz, 3 * S if pos == 0 else 5 * S), t0)
        elif pos in (8, 11):
            poe('baixo', 0.74 * baixo(quinta, 3 * S), t0)
        elif pos == 14:
            poe('baixo', 0.7 * baixo(oitava, 2 * S), t0)
        poe('tri', triangulo(TRI_DB[p8], TRI_TAU[p8]), t0)
        for p, nota, d in MELODIA[ciclo % len(MELODIA)]:
            if p == pos:
                poe('lead', sanfona(nota, d * S * 0.94), t0)
    mix = (G_BAIXO * partes['baixo'] + G_ZAB * partes['zab'] + G_LEAD * partes['lead'] + G_TRI * partes['tri'])[:n]
    fi, fo = int(0.15 * SR), int(0.35 * SR)
    mix[:fi] *= np.linspace(0, 1, fi)
    mix[-fo:] *= np.linspace(1, 0, fo)
    mix *= 0.5 / np.max(np.abs(mix))
    return mix


if __name__ == '__main__':
    seg = float(sys.argv[1]); saida = sys.argv[2]
    y = gerar(seg)
    w = wave.open(saida, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((y * 32767).astype(np.int16).tobytes()); w.close()
    print('ok', saida, round(len(y) / SR, 2), 's')
