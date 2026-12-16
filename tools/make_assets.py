#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (960x540): a prateleira da
mercearia com os potes fictícios da demo; o GIF balança as etiquetas de
preço e carimba o rótulo em destaque."""
import functools
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from rotulos import core  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

W, H = 960, 540
PAREDE = (239, 227, 200)
MADEIRA = (138, 90, 51)
MADEIRA_ESCURA = (110, 68, 35)
PAPEL = (251, 243, 221)
TINTA = (61, 43, 31)
TERRA = (180, 85, 45)
VERDE = (92, 114, 71)
CONTEUDOS = [(74, 31, 51), (224, 165, 46), (77, 107, 53)]
CORES_ROTULO = [(122, 48, 73), (180, 85, 45), (92, 114, 71)]


@functools.lru_cache(maxsize=None)
def fonte(tamanho, negrito=False, serifada=False):
    nome = ("DejaVuSerif-Bold.ttf" if negrito else "DejaVuSerif.ttf") if serifada \
        else ("DejaVuSans-Bold.ttf" if negrito else "DejaVuSans.ttf")
    caminho = f"/usr/share/fonts/truetype/dejavu/{nome}"
    if os.path.exists(caminho):
        return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


def pote(dr, x, y, produto, indice, fase, destaque=False):
    """Pote de vidro com tampa xadrez, rótulo de papel e etiqueta pendurada."""
    larg, alt = 150, 190
    if destaque:
        dr.rounded_rectangle([x - 12, y - 34, x + larg + 12, y + alt + 10], 14,
                             outline=TERRA, width=3)
    # tampa xadrez vermelho/creme
    for i in range(8):
        cor = (163, 63, 36) if i % 2 == 0 else PAPEL
        dr.rectangle([x + 22 + i * 13, y - 22, x + 35 + i * 13, y], fill=cor,
                     outline=(124, 45, 24))
    # vidro e conteúdo
    dr.rounded_rectangle([x, y, x + larg, y + alt], 18,
                         fill=CONTEUDOS[indice], outline=(90, 110, 95), width=4)
    claro = tuple(min(255, c + 70) for c in CONTEUDOS[indice])
    dr.rounded_rectangle([x + 12, y + 10, x + 30, y + alt - 16], 9, fill=claro)
    # rótulo de papel
    cor = CORES_ROTULO[indice]
    dr.rounded_rectangle([x + 14, y + 52, x + larg - 14, y + 150], 10,
                         fill=PAPEL, outline=cor, width=3)
    dr.text((x + larg / 2, y + 66), produto["marca"].upper(),
            font=fonte(9, True), fill=cor, anchor="mm")
    linhas = core._quebrar(produto["nome"], 14)
    for j, linha in enumerate(linhas[:3]):
        dr.text((x + larg / 2, y + 92 + j * 21), linha,
                font=fonte(15, True, serifada=True), fill=TINTA, anchor="mm")
    dr.text((x + larg / 2, y + 140), core.peso_formatado(produto),
            font=fonte(14), fill=TINTA, anchor="mm")
    # etiqueta de preço pendurada, balançando com a fase
    ang = math.radians(10 + 9 * math.sin(fase + indice * 1.7))
    px, py = x + larg - 2, y + 26
    ex, ey = px + 58 * math.sin(ang) + 26, py + 58 * math.cos(ang)
    dr.line([px, py, ex, ey], fill=(138, 109, 79), width=2)
    dr.rounded_rectangle([ex - 38, ey, ex + 38, ey + 32], 4, fill=(255, 248, 230),
                         outline=(185, 141, 79), width=2)
    dr.ellipse([ex - 4, ey + 3, ex + 4, ey + 11], outline=(185, 141, 79), width=2)
    dr.text((ex, ey + 21), produto["preco"], font=fonte(15, True),
            fill=TINTA, anchor="mm")


def tabua(dr, y):
    dr.rectangle([40, y, W - 40, y + 22], fill=MADEIRA, outline=MADEIRA_ESCURA,
                 width=2)
    for x in range(70, W - 60, 92):
        dr.line([x, y + 3, x + 26, y + 19], fill=(125, 80, 41), width=3)
    for x in (110, W - 124):
        dr.polygon([(x, y + 22), (x + 16, y + 22), (x + 16, y + 34),
                    (x + 5, y + 50), (x, y + 50)], fill=MADEIRA_ESCURA)


def cena(fase=0.0, destaque=0, carimbo=0.0):
    im = Image.new("RGB", (W, H), PAREDE)
    dr = ImageDraw.Draw(im)
    dr.text((44, 34), "ARA 860 · Rótulos & Etiquetas",
            font=fonte(31, True, serifada=True), fill=TINTA)
    dr.text((44, 74), "Prateleira da mercearia artesanal — produtos fictícios de exemplo",
            font=fonte(16), fill=(107, 81, 56))
    dr.rounded_rectangle([W - 252, 30, W - 44, 66], 5, fill=PAPEL,
                         outline=MADEIRA_ESCURA, width=2)
    dr.text((W - 148, 48), "127.0.0.1:8600 · local", font=fonte(15),
            fill=TINTA, anchor="mm")
    produtos = core.PRODUTOS_DEMO
    for i, produto in enumerate(produtos):
        pote(dr, 90 + i * 300, 150, produto, i, fase, destaque=(i == destaque))
    tabua(dr, 342)
    # caderneta / folha A4 com a grade embaixo da prateleira
    grade = core.grade_impressao(80, 50)
    dr.rounded_rectangle([90, 404, 560, 502], 8, fill=PAPEL,
                         outline=(185, 141, 79), width=2)
    dr.text((112, 420), "Grade A4 (paisagem): 3 × 3 = 9 rótulos/folha · 57,7%",
            font=fonte(17, True), fill=TINTA)
    for linha in range(grade["linhas"]):
        for coluna in range(grade["colunas"]):
            x = 112 + coluna * 62
            y = 448 + linha * 17
            dr.rounded_rectangle([x, y, x + 54, y + 13], 3, fill=(247, 236, 210),
                                 outline=TERRA, width=1)
    dr.text((316, 462), "margem 10 mm · sangria 3 mm · respiro 4 mm",
            font=fonte(14), fill=(107, 81, 56))
    dr.text((90, 516), "Frente e verso em SVG · campos obrigatórios conferidos · sem rede externa",
            font=fonte(14), fill=(107, 81, 56))
    if carimbo > 0:
        cx, cy = 765, 452
        raio = int(58 * carimbo)
        dr.ellipse([cx - raio, cy - raio * 0.62, cx + raio, cy + raio * 0.62],
                   outline=VERDE, width=4)
        if carimbo > 0.7:
            dr.text((cx, cy), "CAMPOS OK ✓", font=fonte(19, True),
                    fill=VERDE, anchor="mm")
    return im


def main():
    destino = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
    os.makedirs(destino, exist_ok=True)
    cena(fase=0.6, destaque=0, carimbo=1.0).save(
        os.path.join(destino, "print.png"))
    quadros = []
    for i in range(24):
        fase = i * 0.42
        destaque = (i // 8) % 3
        carimbo = min(1.0, max(0.0, (i % 8) / 3.0))
        quadros.append(cena(fase=fase, destaque=destaque, carimbo=carimbo))
    quadros[0].save(os.path.join(destino, "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=110, loop=0)
    print("assets/print.png e assets/demo.gif gerados")


if __name__ == "__main__":
    main()
