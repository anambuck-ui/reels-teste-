#!/usr/bin/env python3
"""Transcreve com o Parakeet TDT v3 (sherpa-onnx) e devolve palavras com tempo.
Uso: python3 transcrever_pk.py audio16k.wav saida.json [threads]"""
import json, sys, wave
import numpy as np
import sherpa_onnx
D = '/home/claude/modelos/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8'
wav, saida = sys.argv[1], sys.argv[2]
th = int(sys.argv[3]) if len(sys.argv) > 3 else 2
w = wave.open(wav); sr = w.getframerate()
x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
rec = sherpa_onnx.OfflineRecognizer.from_transducer(
    encoder=f'{D}/encoder.int8.onnx', decoder=f'{D}/decoder.int8.onnx', joiner=f'{D}/joiner.int8.onnx',
    tokens=f'{D}/tokens.txt', num_threads=th, model_type='nemo_transducer', decoding_method='greedy_search')
# corta em pedaços de ~25 s, no ponto mais silencioso de uma janela de 4 s
n = len(x); cortes = [0]; alvo = 25 * sr
while cortes[-1] + alvo + 6 * sr < n:
    a = cortes[-1] + alvo - 2 * sr; b = a + 4 * sr
    jan = int(0.2 * sr); best = None
    for i in range(a, b - jan, int(0.02 * sr)):
        e = float(np.mean(x[i:i + jan] ** 2))
        if best is None or e < best[0]: best = (e, i + jan // 2)
    cortes.append(best[1])
cortes.append(n)
palavras = []
for a, b in zip(cortes[:-1], cortes[1:]):
    s = rec.create_stream(); s.accept_waveform(sr, x[a:b]); rec.decode_stream(s)
    r = s.result; toks = list(r.tokens); ts = list(r.timestamps)
    cur = None
    for t, tm in zip(toks, ts):
        novo = t.startswith(' ') or t.startswith('▁')
        tt = t.replace('▁', '').strip()
        if novo or cur is None:
            if cur: palavras.append(cur)
            cur = {'p': tt, 'i': round(a / sr + tm, 3)}
        else:
            cur['p'] += tt
        cur['u'] = round(a / sr + tm, 3)
    if cur: palavras.append(cur)
json.dump({'dur': round(n / sr, 3), 'palavras': palavras}, open(saida, 'w'), ensure_ascii=False)
print(len(palavras), 'palavras;', ' '.join(p['p'] for p in palavras)[:400])
