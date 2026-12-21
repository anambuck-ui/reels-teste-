#!/usr/bin/env python3
"""Reel de tabela de 9 s (sem fala): rosto da Dra. num círculo no alto, fundo desfocado, título em caixa
azul-marinho, linhas com veredito colorido e faixa de "siga". Dois modelos: 'vf' (linha + veredito) e
'cal' (calendário em duas colunas).
Uso: python3 tabela.py <nome-da-config> [so_png]"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTES = '/home/claude/edicao/fontes'
EMOJI = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
UP = '/mnt/user-data/uploads'
NAVY = (14, 32, 74); AMARELO = (255, 198, 41); BRANCO = (255, 255, 255)
VERDE = (22, 132, 62); VERMELHO = (214, 40, 40); LARANJA = (232, 120, 20); AZUL = (24, 86, 190)
TINTA = (18, 30, 66)
CIRC = (280, 44, 520)            # x, y, diâmetro do círculo do rosto

TOMADAS = [(f'{UP}/20261124_094236.mp4', 43.0), (f'{UP}/20261124_102108.mp4', 53.0),
           (f'{UP}/20261130_102714.mp4', 6.0), (f'{UP}/20261124_100253.mp4', 57.0)]

CONFIGS = {
    'quem_entra': {
        'modelo': 'vf',
        'titulo': [[('QUEM ', BRANCO), ('ENTRA', AMARELO), (' NA CONTA', BRANCO)], [('DA RENDA DO BPC?', AMARELO)]],
        'linhas': [('\U0001F491', 'Marido ou esposa', 'ENTRA', VERMELHO),
                   ('\U0001F466', 'Filho solteiro que mora junto', 'ENTRA', VERMELHO),
                   ('\U0001F492', 'Filho casado', 'NÃO ENTRA', VERDE),
                   ('\U0001F9D4', 'Filho divorciado ou viúvo', 'NÃO ENTRA', VERDE),
                   ('\U0001F46B', 'Genro e nora', 'NÃO ENTRA', VERDE),
                   ('\U0001F9D1', 'Irmão solteiro que mora junto', 'ENTRA', VERMELHO),
                   ('\U0001F475', 'Pai e mãe que moram junto', 'ENTRA', VERMELHO)],
        'musica': 'trilha_b_9s.wav', 'tomadas': [0, 1, 2, 3]},
    'precisa': {
        'modelo': 'vf',
        'titulo': [[('PRECISA OU ', BRANCO), ('NÃO PRECISA', AMARELO)], [('PRO BPC DO IDOSO?', AMARELO)]],
        'linhas': [('\U0001F382', 'Ter 65 anos ou mais', 'PRECISA', AZUL),
                   ('\U0001F4BC', 'Ter contribuído pro INSS', 'NÃO PRECISA', VERDE),
                   ('\U0001F4CB', 'CadÚnico atualizado', 'PRECISA', AZUL),
                   ('\U0001F3E0', 'Morar de aluguel', 'NÃO PRECISA', VERDE),
                   ('\U0001F446', 'Biometria (CIN, título ou CNH)', 'PRECISA', AZUL),
                   ('\U0001FA7A', 'Laudo médico', 'NÃO PRECISA', VERDE),
                   ('\U0001F4B0', 'Renda de até R$ 405,25 por pessoa', 'PRECISA', AZUL)],
        'musica': 'trilha_b_9s.wav', 'tomadas': [2, 3, 0, 1]},
    'limite2027': {
        'modelo': 'vf',
        'titulo': [[('BPC EM ', BRANCO), ('2027', AMARELO), (':', BRANCO)], [('O NOVO LIMITE DE RENDA', AMARELO)]],
        'linhas': [('\U0001F464', 'Mora sozinho (em 2026: R$ 405)', 'R$ 435', VERDE),
                   ('\U0001F465', 'Família de 2 (em 2026: R$ 810)', 'R$ 870', VERDE),
                   ('\U0001F3E0', 'Família de 3 (em 2026: R$ 1.215)', 'R$ 1.305', VERDE),
                   ('\U0001F3E1', 'Família de 4 (em 2026: R$ 1.621)', 'R$ 1.741', VERDE),
                   ('\U0001F474', 'Aposentadoria de 1 mínimo do marido 65+', 'FICA FORA', AZUL),
                   ('\U0001F4CC', 'Valor de 2027 sai por decreto em dezembro', 'PREVISTO', LARANJA)],
        'musica': 'trilha_b_9s.wav', 'tomadas': [0, 2, 3, 1]},
    'entra': {
        'modelo': 'vf',
        'titulo': [[('ENTRA OU ', BRANCO), ('NÃO ENTRA', AMARELO)], [('NA RENDA DO BPC?', AMARELO)]],
        'linhas': [('\U0001F474', 'Aposentadoria de 1 mínimo do marido 65+', 'NÃO ENTRA', VERDE),
                   ('\U0001F9D1', 'Salário do filho solteiro que mora junto', 'ENTRA', LARANJA),
                   ('\U0001F48D', 'Salário do filho casado que mora junto', 'NÃO ENTRA', VERDE),
                   ('\U0001F91D', 'Renda do genro ou da nora', 'NÃO ENTRA', VERDE),
                   ('\U0001F9FE', 'Bolsa Família', 'ENTRA', LARANJA),
                   ('\U0001F475', 'BPC de outro idoso da casa', 'NÃO ENTRA', VERDE),
                   ('\U0001F6E0', 'Bico ou trabalho informal', 'ENTRA', LARANJA)],
        'musica': 'trilha_b_9s.wav', 'tomadas': [1, 3, 0, 2]},
    'muda2027': {
        'modelo': 'vf',
        'titulo': [[('BPC LOAS EM ', BRANCO), ('2027', AMARELO), (':', BRANCO)], [('O QUE MUDA?', AMARELO)]],
        'linhas': [('\U0001F382', 'Idade: 65 anos ou mais', 'NÃO MUDA', AZUL),
                   ('\U0001F4B0', 'Renda de até 1/4 do mínimo por pessoa', 'NÃO MUDA', AZUL),
                   ('\U0001F4B5', 'Valor: R$ 1.741 (previsto)', 'MUDA', LARANJA),
                   ('⏳', 'Atrasado só após 90 dias (anunciado)', 'MUDA', LARANJA),
                   ('\U0001F3E0', 'Mora sozinho: entrevista do CadÚnico em casa', 'MUDA', LARANJA),
                   ('\U0001F4BC', 'Não precisa ter contribuído', 'NÃO MUDA', AZUL),
                   ('\U0001F381', '13º salário (o BPC não tem)', 'NÃO MUDA', AZUL)],
        'musica': 'trilha_b_9s.wav', 'tomadas': [3, 1, 2, 0]},
    'ec143': {
        'modelo': 'vf',
        'titulo': [[('BPC LOAS: A ', BRANCO), ('EMENDA 143', AMARELO)], [('O QUE MUDOU?', AMARELO)]],
        'linhas': [('\U0001F382', 'Idade: 65 anos ou mais', 'NÃO MUDA', AZUL),
                   ('\U0001F4B0', 'Renda de até 1/4 do mínimo por pessoa', 'NÃO MUDA', AZUL),
                   ('\U0001F4B5', 'Valor: 1 salário mínimo', 'NÃO MUDA', AZUL),
                   ('\U0001F4CC', 'Atrasado conta só desde o pedido no INSS', 'MUDA', LARANJA),
                   ('\U0001F9FE', 'Na renda, só desconta o que a lei prevê', 'MUDA', LARANJA),
                   ('\U0001FA7A', 'Perícia na Justiça segue a do INSS', 'MUDA', LARANJA),
                   ('\U0001F50D', 'Revisão dos benefícios: permanente', 'MUDA', LARANJA)],
        'musica': 'trilha_b_9s.wav', 'tomadas': [2, 3, 0, 1]},
    'dezembro': {
        'modelo': 'cal',
        'titulo': [[('BPC DE ', BRANCO), ('DEZEMBRO', AMARELO), (':', BRANCO)], [('QUE DIA CAI?', AMARELO)]],
        'sub': 'pelo último número do benefício, antes do tracinho',
        'colunas': [('RECEBE EM DEZEMBRO', [('1', '22/12'), ('2', '23/12'), ('3', '28/12'), ('4', '29/12'), ('5', '30/12')]),
                    ('RECEBE EM JANEIRO', [('6', '04/01'), ('7', '05/01'), ('8', '06/01'), ('9', '07/01'), ('0', '08/01')])],
        'musica': 'trilha_b_9s.wav', 'tomadas': [1, 0, 3, 2]},
    'prazo': {
        'modelo': 'ab',
        'titulo': [[('CADÚNICO NO ', BRANCO), ('BPC LOAS', AMARELO), (':', BRANCO)], [('O PRAZO MUDOU DE NOVO', AMARELO)]],
        'antes': ('ANTES', '31/12/2026'), 'agora': ('AGORA', '31/12/2027'),
        'quem': ('Vale pra quem pediu ou recebe o BPC e usou o', 'Formulário de Impossibilidade', 'ex.: idoso acamado, que não podia ir ao CRAS'),
        'aviso': ('Quem não regularizar o CadÚnico até lá', 'pode ter o BPC negado ou cessado'),
        'fonte': 'Instrução Normativa Conjunta nº 2, de 03/11/2026 (MDS)',
        'musica': 'trilha_b_9s.wav', 'tomadas': [2, 0, 3, 1]},
    'prazo90': {
        'modelo': 'ab',
        'titulo': [[('PEDIDO DO ', BRANCO), ('BPC LOAS', AMARELO), (':', BRANCO)], [('QUANDO VIRA ATRASADO?', AMARELO)]],
        'antes': ('HOJE', '45 DIAS'), 'agora': ('EM 2027', '90 DIAS'),
        'quem': ('Mudança anunciada pela presidência do INSS', 'Ainda depende de norma', 'o acordo no STF já fala em até 90 dias pro BPC'),
        'aviso': ('Recebeu carta de exigência?', '30 dias pra entregar os papéis'),
        'fonte': 'Portaria DIRBEN/INSS nº 1.363/2026 (exigência)',
        'musica': 'trilha_b_9s.wav', 'tomadas': [0, 2, 1, 3]},
}


def fonte(nome, tam):
    return ImageFont.truetype(f'{FONTES}/Montserrat-{nome}.ttf', tam)


_EM = None


def emoji(ch, tam):
    global _EM
    if _EM is None:
        _EM = ImageFont.truetype(EMOJI, 109)
    im = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), ch, font=_EM, embedded_color=True)
    bb = im.getbbox()
    if not bb:
        return None
    im = im.crop(bb)
    esc = tam / max(im.size)
    return im.resize((max(1, int(im.width * esc)), max(1, int(im.height * esc))), Image.LANCZOS)


def sombra(im, caixa, raio, desloc=8, alfa=95):
    s = Image.new('RGBA', im.size, (0, 0, 0, 0))
    x0, y0, x1, y1 = caixa
    ImageDraw.Draw(s).rounded_rectangle([x0 + 3, y0 + desloc, x1 + 3, y1 + desloc], raio, fill=(0, 0, 0, alfa))
    s = s.filter(ImageFilter.GaussianBlur(7))
    im.alpha_composite(s)


def titulo(im, linhas, y0, tam=72):
    d = ImageDraw.Draw(im)
    f = fonte('Black', tam)
    while max(sum(d.textlength(t, font=f) for t, _ in l) for l in linhas) > 930:
        tam -= 2; f = fonte('Black', tam)
    alt = int(tam * 1.18)
    bh = alt * len(linhas) + 56
    caixa = [40, y0, 1040, y0 + bh]
    sombra(im, caixa, 34)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(caixa, 34, fill=NAVY + (246,))
    for n, l in enumerate(linhas):
        w = sum(d.textlength(t, font=f) for t, _ in l)
        x = (1080 - w) / 2
        for t, cor in l:
            d.text((x, y0 + 24 + n * alt), t, font=f, fill=cor)
            x += d.textlength(t, font=f)
    return y0 + bh


def faixa_siga(im, y):
    d = ImageDraw.Draw(im)
    f = fonte('Bold', 32)
    partes = [('Siga ', BRANCO), ('@anamarabuck', AMARELO), (' pra não perder a próxima', BRANCO)]
    w = sum(d.textlength(t, font=f) for t, _ in partes)
    caixa = [(1080 - w) / 2 - 34, y, (1080 + w) / 2 + 34, y + 74]
    d.rounded_rectangle(caixa, 37, fill=NAVY + (240,))
    x = (1080 - w) / 2
    for t, cor in partes:
        d.text((x, y + 17), t, font=f, fill=cor)
        x += d.textlength(t, font=f)


def anel(im):
    x, y, dia = CIRC
    s = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).ellipse([x - 4, y + 6, x + dia + 4, y + dia + 14], outline=(0, 0, 0, 110), width=16)
    im.alpha_composite(s.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(im).ellipse([x - 7, y - 7, x + dia + 7, y + dia + 7], outline=BRANCO + (255,), width=9)


def quebra(d, texto, f, larg):
    pal = texto.split(); linhas = []; cur = ''
    for p in pal:
        t = (cur + ' ' + p).strip()
        if d.textlength(t, font=f) <= larg:
            cur = t
        else:
            linhas.append(cur); cur = p
    linhas.append(cur)
    return linhas


def png_vf(cfg, arq):
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
    anel(im)
    y = titulo(im, cfg['titulo'], 596) + 22
    d = ImageDraw.Draw(im)
    H, GAP = 90, 9
    for em, texto, ver, cor in cfg['linhas']:
        d.rounded_rectangle([40, y, 716, y + H], 18, fill=(255, 255, 255, 232))
        e = emoji(em, 56)
        if e:
            im.alpha_composite(e, (58 + (56 - e.width) // 2, y + (H - e.height) // 2))
        d = ImageDraw.Draw(im)
        f = fonte('Bold', 38)
        ls = quebra(d, texto, f, 570)
        if len(ls) > 1:
            f = fonte('Bold', 33); ls = quebra(d, texto, f, 570)
        alt = int(f.size * 1.16)
        ty = y + (H - alt * len(ls)) / 2 - 3
        for n, l in enumerate(ls):
            d.text((130, ty + n * alt), l, font=f, fill=TINTA)
        d.rounded_rectangle([726, y, 1040, y + H], 18, fill=cor + (255,))
        tam = 38; fv = fonte('ExtraBold', tam)
        while d.textlength(ver, font=fv) > 286:
            tam -= 1; fv = fonte('ExtraBold', tam)
        w = d.textlength(ver, font=fv)
        d.text((726 + (314 - w) / 2, y + (H - tam * 1.2) / 2), ver, font=fv, fill=BRANCO)
        y += H + GAP
    faixa_siga(im, y + 10)
    im.save(arq)


def png_cal(cfg, arq):
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
    anel(im)
    y = titulo(im, cfg['titulo'], 596)
    d = ImageDraw.Draw(im)
    fs = fonte('SemiBold', 31)
    w = d.textlength(cfg['sub'], font=fs)
    d.rounded_rectangle([(1080 - w) / 2 - 26, y + 12, (1080 + w) / 2 + 26, y + 70], 29, fill=(255, 255, 255, 232))
    d.text(((1080 - w) / 2, y + 22), cfg['sub'], font=fs, fill=TINTA)
    y += 88
    H, GAP = 100, 10
    for c, (cab, itens) in enumerate(cfg['colunas']):
        x0 = 40 + c * 508
        x1 = x0 + 492
        fc = fonte('ExtraBold', 31)
        wc = d.textlength(cab, font=fc)
        d.rounded_rectangle([x0, y, x1, y + 62], 16, fill=(AZUL if c == 0 else LARANJA) + (255,))
        d.text((x0 + (492 - wc) / 2, y + 12), cab, font=fc, fill=BRANCO)
        yy = y + 62 + GAP
        for final, data in itens:
            d.rounded_rectangle([x0, yy, x0 + 200, yy + H], 18, fill=VERDE + (255,))
            fl = fonte('Bold', 27); fn = fonte('Black', 54)
            d.text((x0 + 22, yy + 34), 'FINAL', font=fl, fill=BRANCO)
            d.text((x0 + 122, yy + 16), final, font=fn, fill=BRANCO)
            d.rounded_rectangle([x0 + 208, yy, x1, yy + H], 18, fill=(255, 255, 255, 236))
            fd = fonte('Black', 60)
            wd = d.textlength(data, font=fd)
            d.text((x0 + 208 + (284 - wd) / 2, yy + 13), data, font=fd, fill=TINTA)
            yy += H + GAP
    faixa_siga(im, yy + 8)
    im.save(arq)


def png_ab(cfg, arq):
    """Antes x agora: duas datas grandes lado a lado, pra quem vale, o aviso e a fonte."""
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
    anel(im)
    y = titulo(im, cfg['titulo'], 596) + 22
    d = ImageDraw.Draw(im)
    H = 236
    for c, (chave, cab_cor, cor_data, tam) in enumerate((('antes', (108, 117, 138), (120, 128, 146), 62), ('agora', VERDE, TINTA, 70))):
        cab, data = cfg[chave]
        x0 = 40 + c * 508; x1 = x0 + 492
        d.rounded_rectangle([x0, y, x1, y + H], 22, fill=(255, 255, 255, 240))
        d.rounded_rectangle([x0, y, x1, y + 70], 22, fill=cab_cor + (255,))
        d.rectangle([x0, y + 40, x1, y + 70], fill=cab_cor + (255,))
        fc = fonte('ExtraBold', 40)
        w = d.textlength(cab, font=fc)
        d.text((x0 + (492 - w) / 2, y + 11), cab, font=fc, fill=BRANCO)
        fd = fonte('Black', tam)
        w = d.textlength(data, font=fd)
        ty = y + 70 + (H - 70 - tam * 1.2) / 2
        d.text((x0 + (492 - w) / 2, ty), data, font=fd, fill=cor_data)
        if chave == 'antes':
            d.line([x0 + (492 - w) / 2 - 8, ty + tam * 0.66, x0 + (492 + w) / 2 + 8, ty + tam * 0.66], fill=VERMELHO + (255,), width=9)
    cx, cy = 540, y + 70 + (H - 70) / 2
    d.ellipse([cx - 44, cy - 44, cx + 44, cy + 44], fill=NAVY + (255,), outline=BRANCO + (255,), width=5)
    d.polygon([(cx - 16, cy - 22), (cx + 22, cy), (cx - 16, cy + 22)], fill=AMARELO + (255,))
    y += H + 14
    l1, l2, l3 = cfg['quem']
    d.rounded_rectangle([40, y, 1040, y + 182], 22, fill=(255, 255, 255, 236))
    f1, f2, f3 = fonte('SemiBold', 34), fonte('Black', 50), fonte('Medium', 29)
    for t, f, cor, dy in ((l1, f1, TINTA, 16), (l2, f2, NAVY, 60), (l3, f3, (84, 94, 118), 130)):
        w = d.textlength(t, font=f)
        d.text(((1080 - w) / 2, y + dy), t, font=f, fill=cor)
    y += 182 + 12
    a1, a2 = cfg['aviso']
    d.rounded_rectangle([40, y, 1040, y + 128], 22, fill=LARANJA + (255,))
    fa1, fa2 = fonte('Bold', 35), fonte('Black', 41)
    w = d.textlength(a1, font=fa1); d.text(((1080 - w) / 2, y + 16), a1, font=fa1, fill=BRANCO)
    w = d.textlength(a2, font=fa2); d.text(((1080 - w) / 2, y + 62), a2, font=fa2, fill=BRANCO)
    y += 128 + 12
    ff = fonte('SemiBold', 27)
    w = d.textlength(cfg['fonte'], font=ff)
    d.rounded_rectangle([(1080 - w) / 2 - 24, y, (1080 + w) / 2 + 24, y + 50], 25, fill=(255, 255, 255, 225))
    d.text(((1080 - w) / 2, y + 8), cfg['fonte'], font=ff, fill=TINTA)
    faixa_siga(im, y + 62)
    im.save(arq)


def video(nome, cfg):
    png = f'{AQUI}/{nome}.png'
    {'vf': png_vf, 'cal': png_cal, 'ab': png_ab}[cfg['modelo']](cfg, png)
    x, y, dia = CIRC
    masc = Image.new('L', (dia, dia), 0)
    ImageDraw.Draw(masc).ellipse([0, 0, dia - 1, dia - 1], fill=255)
    masc.save(f'{AQUI}/mascara.png')
    if len(sys.argv) > 2 and sys.argv[2] == 'so_png':
        return
    ent = []
    for i in cfg['tomadas']:
        arq, ini = TOMADAS[i]
        ent += ['-ss', str(ini), '-t', '2.25', '-i', arq]
    n = len(cfg['tomadas'])
    fc = ''.join(f'[{i}:v]setpts=PTS-STARTPTS,fps=30[t{i}];' for i in range(n))
    fc += ''.join(f'[t{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=0,'
    fc += ('zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,'
           'zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=saturation=1.06:contrast=1.03,split=2[a][b];')
    fc += '[a]scale=216:384,boxblur=5:2,scale=1080:1920:flags=bicubic,eq=brightness=-0.16:saturation=0.85[bg];'
    fc += f'[b]crop=900:900:90:300,scale={dia}:{dia},format=rgba[c0];[{n}:v]format=gray[m];[c0][m]alphamerge[c1];'
    fc += f'[bg][c1]overlay={x}:{y}[v1];[v1][{n + 1}:v]overlay=0:0,format=yuv420p[v]'
    saida = f'{AQUI}/saida/{nome}.mp4'
    os.makedirs(f'{AQUI}/saida', exist_ok=True)
    cmd = (['ffmpeg', '-nostdin', '-v', 'error', '-y'] + ent + ['-loop', '1', '-i', f'{AQUI}/mascara.png', '-loop', '1', '-i', png,
           '-i', f'{AQUI}/{cfg["musica"]}', '-filter_complex', fc, '-map', '[v]', '-map', f'{n + 2}:a', '-t', '9.0',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709',
           '-color_trc', 'bt709', '-colorspace', 'bt709', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
           '-movflags', '+faststart', saida])
    subprocess.run(cmd, check=True)
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', '4.6', '-i', saida, '-frames:v', '1', '-q:v', '3', f'{AQUI}/saida/capa_{nome}.jpg'], check=True)
    print('ok', saida)


if __name__ == '__main__':
    nome = sys.argv[1]
    video(nome, CONFIGS[nome])
