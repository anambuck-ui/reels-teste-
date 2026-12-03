import json, subprocess, sys
sys.path.insert(0, '/home/claude/edicao')
from auditar_cortes import energia
casos = [
    ('P1 prazo vigor|a', '/mnt/user-data/uploads/20261201_111827.mp4', 33.9, 35.3),
    ('P1b prazo destino 38.36', '/mnt/user-data/uploads/20261201_111827.mp4', 37.9, 38.9),
    ('P2 prazo porém|a ... seja,|a', '/mnt/user-data/uploads/20261201_111827.mp4', 70.5, 71.4),
    ('P2b prazo seja,|a', '/mnt/user-data/uploads/20261201_111827.mp4', 73.0, 74.2),
    ('P6 dez negado|Se', '/mnt/user-data/uploads/20261201_114452.mp4', 49.2, 50.1),
    ('P7 casado |Sua', '/mnt/user-data/uploads/20261201_113619.mp4', 0.5, 1.5),
    ('P8 casado ou|você', '/mnt/user-data/uploads/20261201_113619.mp4', 81.3, 82.7),
    ('P3 idade interessa|deixa', '/mnt/user-data/uploads/20261201_114209.mp4', 87.9, 89.1),
]
for nome, src, a, b in casos:
    db = energia(src)
    linha = ' '.join(f'{a + k * 0.01:.2f}:{db[int((a + k * 0.01) / 0.005)]:.0f}' for k in range(int((b - a) / 0.01)) if k % 2 == 0)
    w = f'/tmp/claude-0/insp_{nome.split()[0]}.wav'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', str(a - 0.6), '-t', str(b - a + 1.2), '-i', src, '-vn', '-ac', '1', '-ar', '16000', w], check=True)
    subprocess.run(['python3', '/home/claude/edicao/transcrever_pk.py', w, w + '.json', '2'], capture_output=True)
    P = json.load(open(w + '.json'))['palavras']
    txt = ' '.join(f"{p['p']}({a - 0.6 + p['i']:.2f}-{a - 0.6 + p['u']:.2f})" for p in P)
    print(f'--- {nome}\n  ASR: {txt}\n  dB: {linha}\n')
