#!/usr/bin/env python3
# gerar_stories.py · skill social-stories (social-media, Buck e Marin) · versão de 05/11/2026, 14h30 (quadro do reel)
# 07/12/2026: campo "hora" (dica do Afonso Molina: colocar horário no story), uma etiqueta pequena com o horário no topo.
# Quadros de story no modelo simples (pedido do Nygard em 05/11/2026): fundo azul-marinho liso,
# letra simples (Montserrat), texto branco, sem etiqueta, sem cartão, sem destaque e sem foto.
# Uso:
#   python3 gerar_stories.py lote.json pasta_saida
# lote.json: {"quadros": [{"topo": "...", "texto": "...", "fonte": "...", "figurinha": false, "hora": "08h30"}, ...]}
import json, os, subprocess, sys, tarfile, tempfile
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
TOPO, PE = 250, 1600
MARGEM = 100
NAVY = (11, 31, 80)
BRANCO = (255, 255, 255)
CLARO = (183, 197, 232)
APAGADO = (150, 168, 210)
AMARELO = (247, 201, 72)
CACHE = os.path.expanduser("~/.cache/fontes-stories")
VEU = 0.6
ETQ_H, ETQ_V = 30, 14
FIG_LINK = 130
HORA_ALT = 90                     # espaço do horário no topo (07/12)
_avisos = []


def _fc(padrao, precisa):
    try:
        out = subprocess.run(["fc-match", "-f", "%{file}|%{family}", padrao],
                             capture_output=True, text=True, timeout=10).stdout
        arq, fam = out.split("|", 1)
        if precisa in fam and os.path.exists(arq):
            return arq
    except Exception:
        pass
    return None


def caminho_fonte(peso):
    nome = {500: "Medium", 600: "SemiBold"}[peso]
    # 07/12: a Montserrat do sistema é variável ([wght]) e o PIL abre no Thin; os arquivos estáticos vêm antes
    local = {500: "/home/claude/edicao/fontes/Montserrat-Medium.ttf", 600: "/home/claude/edicao/fontes/Montserrat-SemiBold.ttf"}[peso]
    if os.path.exists(local):
        return local
    achou = _fc(f"Montserrat:style={nome}", "Montserrat")
    if achou and "[" not in achou:
        return achou
    alvo = os.path.join(CACHE, f"montserrat-latin-{peso}-normal.woff")
    if not os.path.exists(alvo):
        try:
            os.makedirs(CACHE, exist_ok=True)
            tmp = tempfile.mkdtemp()
            subprocess.run(["npm", "pack", "@fontsource/montserrat", "--silent"], cwd=tmp,
                           check=True, capture_output=True, timeout=180)
            tgz = next(f for f in os.listdir(tmp) if f.endswith(".tgz"))
            with tarfile.open(os.path.join(tmp, tgz)) as t:
                for p in (500, 600):
                    m = t.getmember(f"package/files/montserrat-latin-{p}-normal.woff")
                    with t.extractfile(m) as src, open(os.path.join(CACHE, os.path.basename(m.name)), "wb") as dst:
                        dst.write(src.read())
        except Exception as e:
            _avisos.append(f"sem a Montserrat ({e.__class__.__name__}); usei outra letra simples")
    if os.path.exists(alvo):
        return alvo
    return (_fc(f"Inter:style={nome}", "Inter")
            or _fc("DejaVu Sans:style=" + ("Bold" if peso == 600 else "Book"), "DejaVu"))


def carregar(peso, tam):
    arq = caminho_fonte(peso)
    return ImageFont.truetype(arq, tam) if arq else ImageFont.load_default(tam)


PARAGRAFO = 0.55


def quebrar(d, texto, fnt, largura):
    linhas = []
    for i, par in enumerate((texto or "").split("\n")):
        if i and linhas:
            linhas.append(None)
        atual = ""
        for palavra in par.split():
            teste = f"{atual} {palavra}".strip()
            if d.textlength(teste.replace("~", " "), font=fnt) <= largura or not atual:
                atual = teste
            else:
                linhas.append(atual)
                atual = palavra
        if atual:
            linhas.append(atual)
    return [l.replace("~", " ") if l is not None else None for l in linhas]


def altura(linhas, tam, altura_linha):
    return int(sum(tam * altura_linha if l is not None else tam * PARAGRAFO for l in linhas))


def bloco(d, texto, peso, tam, largura, altura_linha):
    fnt = carregar(peso, tam)
    linhas = quebrar(d, texto, fnt, largura)
    larg_max = max([d.textlength(l, font=fnt) for l in linhas if l is not None] or [0])
    return fnt, linhas, altura(linhas, tam, altura_linha), larg_max


def desenhar(d, x, y, fnt, linhas, tam, altura_linha, cor):
    for l in linhas:
        if l is None:
            y += tam * PARAGRAFO
            continue
        d.text((x, y), l, font=fnt, fill=cor)
        y += tam * altura_linha


def fundo_com_veu(caminho, veu):
    foto = Image.open(caminho).convert("RGB")
    esc = max(W / foto.width, H / foto.height)
    foto = foto.resize((round(foto.width * esc), round(foto.height * esc)), Image.LANCZOS)
    x0, y0 = (foto.width - W) // 2, (foto.height - H) // 2
    foto = foto.crop((x0, y0, x0 + W, y0 + H))
    return Image.blend(foto, Image.new("RGB", (W, H), NAVY), max(0.0, min(1.0, veu)))


def quadro(q, n):
    fundo = q.get("fundo")
    im = fundo_com_veu(fundo, float(q.get("veu", VEU))) if fundo else Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    larg = W - 2 * MARGEM
    texto, topo, fonte = q.get("texto", ""), q.get("topo", ""), q.get("fonte", "")
    figurinha = bool(q.get("figurinha"))
    link = bool(q.get("link"))
    destaque = q.get("destaque") if q.get("destaque") in ("amarelo", "etiqueta") else None
    hora = q.get("hora", "")
    inicio = TOPO + (HORA_ALT if hora else 0)
    if hora:
        fh = carregar(600, 40)
        wh = d.textlength(hora, font=fh)
        d.rounded_rectangle((MARGEM, TOPO, MARGEM + wh + 44, TOPO + 64), radius=32, outline=CLARO, width=3)
        d.text((MARGEM + 22, TOPO + 9), hora, font=fh, fill=CLARO)
    palavras = len(texto.split())
    if palavras > 40:
        _avisos.append(f"quadro {n}: {palavras} palavras no texto (o limite é 35 a 40)")

    f_fnt, f_lin, f_alt, _ = bloco(d, fonte, 500, 34, larg, 1.3)
    pe_bloco = PE - 40
    if fonte:
        desenhar(d, MARGEM, pe_bloco - f_alt, f_fnt, f_lin, 34, 1.3, APAGADO)
        pe_bloco -= f_alt + 70
    limite = (inicio + 620) if figurinha else pe_bloco
    if link:
        limite = min(limite, PE - 120 - FIG_LINK - 60)

    for tam in range(80, 50, -2):
        if destaque:
            t_tam = max(46, min(60, int(tam * 0.75)))
            t_fnt, t_lin, t_alt, t_larg = bloco(d, topo, 600, t_tam, larg - (60 if destaque == "etiqueta" else 0), 1.3)
            if destaque == "etiqueta":
                t_alt += 2 * ETQ_V
        else:
            t_tam = max(38, min(46, int(tam * 0.6)))
            t_fnt, t_lin, t_alt, _ = bloco(d, topo, 500, t_tam, larg, 1.3)
        x_fnt, x_lin, x_alt, _ = bloco(d, texto, 600, tam, larg, 1.26)
        vao = 48 if (topo and texto) else 0
        total = t_alt + vao + x_alt
        if inicio + 40 + total <= limite:
            break
    else:
        raise SystemExit(f"quadro {n}: o texto não coube. Corte palavras (nunca diminua a letra abaixo de 52).")

    if figurinha:
        y = inicio + 50
    else:
        livre = limite - (inicio + 40)
        y = inicio + 40 + max(0, int((livre - total) * 0.45))
    if topo:
        if destaque == "etiqueta":
            d.rounded_rectangle((MARGEM, y, MARGEM + t_larg + 2 * ETQ_H, y + t_alt), radius=t_alt // 2, fill=AMARELO)
            desenhar(d, MARGEM + ETQ_H, y + ETQ_V - int(t_tam * 0.06), t_fnt, t_lin, t_tam, 1.3, NAVY)
        else:
            desenhar(d, MARGEM, y, t_fnt, t_lin, t_tam, 1.3, AMARELO if destaque else CLARO)
        y += t_alt + vao
    desenhar(d, MARGEM, y, x_fnt, x_lin, tam, 1.26, BRANCO)
    centro_link = None
    if link:
        centro_link = min(PE - 120 - FIG_LINK // 2, int(y + x_alt + 60 + FIG_LINK // 2))
    return im, tam, centro_link


def folha(imgs, destino):
    esc, vao = 0.2, 24
    w, h = int(W * esc), int(H * esc)
    por_linha = min(6, len(imgs))
    linhas = (len(imgs) + por_linha - 1) // por_linha
    fl = Image.new("RGB", (vao + por_linha * (w + vao), vao + linhas * (h + 56)), (245, 244, 240))
    d = ImageDraw.Draw(fl)
    num = carregar(600, 26)
    for i, im in enumerate(imgs):
        x = vao + (i % por_linha) * (w + vao)
        y = vao + (i // por_linha) * (h + 56)
        fl.paste(im.resize((w, h), Image.LANCZOS), (x, y))
        d.text((x, y + h + 10), str(i + 1), font=num, fill=NAVY)
    fl.save(destino, quality=90)


def main():
    if len(sys.argv) != 3:
        raise SystemExit("uso: python3 gerar_stories.py lote.json pasta_saida")
    lote = json.load(open(sys.argv[1], encoding="utf-8"))
    quadros = lote["quadros"] if isinstance(lote, dict) else lote
    saida = sys.argv[2]
    os.makedirs(saida, exist_ok=True)
    imgs, txt = [], []
    for n, q in enumerate(quadros, 1):
        im, tam, centro_link = quadro(q, n)
        arq = os.path.join(saida, f"{n:02d}.jpg")
        im.save(arq, quality=92, subsampling=0)
        imgs.append(im)
        partes = [q.get("topo", ""), q.get("texto", ""), q.get("fonte", "")]
        txt.append(" ".join(p.replace("~", " ").replace("\n", " ") for p in partes if p))
        print(f"{arq}: letra {tam}" + (" · meio livre para a figurinha" if q.get("figurinha") else "")
              + (f" · figurinha de link: centro em y={centro_link}" if centro_link else ""))
    folha(imgs, os.path.join(saida, "folha.jpg"))
    with open(os.path.join(saida, "lote.txt"), "w", encoding="utf-8") as f:
        f.write("\n\n".join(txt) + "\n")
    print(f"{len(imgs)} quadros, folha.jpg e lote.txt em {saida}")
    for a in _avisos:
        print("Aviso:", a)


if __name__ == "__main__":
    main()
