"""Núcleo do ARA 860: validação de campos, rótulo SVG frente/verso e
grade de impressão em folha A4. Só biblioteca padrão, sem rede.

Todos os produtos da demo são fictícios (exemplo): nomes, produtores,
lotes e validades foram inventados para demonstração. A validação aqui
é uma conferência de completude dos campos — não substitui a legislação
de rotulagem vigente nem a orientação de um profissional da área.
"""
import hashlib
import html
import math
import re
from datetime import date

FOLHA_A4_MM = (210.0, 297.0)
DATA_REFERENCIA = "2026-12-15"  # fixa: demo determinística

CAMPOS_OBRIGATORIOS = (
    "nome", "peso_liquido", "ingredientes", "validade", "lote", "produtor",
)
UNIDADES = ("g", "kg", "ml", "l", "un")
CORES = {
    "papel": "#f7ecd2", "tinta": "#3d2b1f", "terracota": "#b4552d",
    "verde": "#5c7247", "mostarda": "#d9a441", "vinho": "#7a3049",
}


class ErroRotulo(ValueError):
    pass


def _texto(valor):
    return str(valor).strip() if valor is not None else ""


def _peso(produto):
    """Aceita {'valor': 240, 'unidade': 'g'} ou texto '240 g'."""
    bruto = produto.get("peso_liquido")
    if isinstance(bruto, dict):
        try:
            valor = float(bruto.get("valor"))
        except (TypeError, ValueError):
            return None
        unidade = _texto(bruto.get("unidade")).lower()
        if valor <= 0 or unidade not in UNIDADES:
            return None
        return valor, unidade
    m = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s*(g|kg|ml|l|un)", _texto(bruto).lower())
    if not m:
        return None
    valor = float(m.group(1).replace(",", "."))
    return (valor, m.group(2)) if valor > 0 else None


def peso_formatado(produto):
    peso = _peso(produto)
    if not peso:
        return ""
    valor, unidade = peso
    numero = f"{valor:.3f}".rstrip("0").rstrip(".").replace(".", ",")
    return f"{numero} {unidade}"


def validar(produto, referencia=DATA_REFERENCIA):
    """Confere os campos obrigatórios; devolve erros e avisos."""
    if not isinstance(produto, dict):
        raise ErroRotulo("produto precisa ser um objeto JSON")
    erros, avisos = [], []
    if len(_texto(produto.get("nome"))) < 3:
        erros.append("nome: informe o nome do produto (mín. 3 letras)")
    if _peso(produto) is None:
        erros.append("peso_liquido: informe valor e unidade (ex.: 240 g)")
    ingredientes = produto.get("ingredientes")
    if (not isinstance(ingredientes, list) or not ingredientes
            or any(not _texto(i) for i in ingredientes)):
        erros.append("ingredientes: liste ao menos um ingrediente")
    validade = _texto(produto.get("validade"))
    try:
        dia = date.fromisoformat(validade)
    except ValueError:
        erros.append("validade: use a data no formato AAAA-MM-DD")
    else:
        if dia < date.fromisoformat(referencia):
            avisos.append(f"validade: {validade} já passou da data de "
                          f"referência {referencia}")
    if not _texto(produto.get("lote")):
        erros.append("lote: informe o código do lote")
    produtor = produto.get("produtor")
    if not isinstance(produtor, dict) or not _texto(produtor.get("nome")):
        erros.append("produtor.nome: informe quem produz")
    elif not _texto(produtor.get("endereco")):
        avisos.append("produtor.endereco: endereço ausente no verso")
    if not _texto(produto.get("conservacao")):
        avisos.append("conservacao: modo de conservação ausente")
    if produto.get("alergenos") is None:
        avisos.append("alergenos: declare alergênicos (ou lista vazia)")
    return {"valido": not erros, "erros": erros, "avisos": avisos,
            "campos_obrigatorios": list(CAMPOS_OBRIGATORIOS)}


def _quebrar(texto, largura):
    linhas, atual = [], ""
    for palavra in _texto(texto).split():
        candidata = f"{atual} {palavra}".strip()
        if len(candidata) > largura and atual:
            linhas.append(atual)
            atual = palavra
        else:
            atual = candidata
    if atual:
        linhas.append(atual)
    return linhas or [""]


def _esc(texto):
    return html.escape(_texto(texto), quote=True)


def _moldura(largura, altura, cor):
    return [
        f'<rect x="2" y="2" width="{largura-4}" height="{altura-4}" rx="14" '
        f'fill="{CORES["papel"]}" stroke="{cor}" stroke-width="3"/>',
        f'<rect x="10" y="10" width="{largura-20}" height="{altura-20}" rx="9" '
        f'fill="none" stroke="{cor}" stroke-width="1" stroke-dasharray="4 3"/>',
    ]


def rotulo_frente_svg(produto, largura=360, altura=240):
    """Frente do rótulo: marca, nome do produto, peso e selo artesanal."""
    cor = _texto(produto.get("cor")) or CORES["terracota"]
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", cor):
        cor = CORES["terracota"]
    marca = _texto(produto.get("marca")) or "Feito à mão"
    cx = largura // 2
    partes = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" '
              f'height="{altura}" viewBox="0 0 {largura} {altura}" '
              f'role="img" aria-label="Frente do rótulo">']
    partes += _moldura(largura, altura, cor)
    partes.append(
        f'<circle cx="{cx}" cy="52" r="26" fill="none" stroke="{cor}" '
        f'stroke-width="2"/><path d="M{cx-14} 58 q14 -22 28 0 q-14 8 -28 0" '
        f'fill="{CORES["verde"]}"/>'
        f'<text x="{cx}" y="98" text-anchor="middle" font-family="Georgia,serif" '
        f'font-size="15" letter-spacing="3" fill="{cor}">{_esc(marca.upper())}</text>')
    y = 132
    for linha in _quebrar(produto.get("nome"), 24)[:3]:
        partes.append(
            f'<text x="{cx}" y="{y}" text-anchor="middle" '
            f'font-family="Georgia,serif" font-weight="bold" font-size="27" '
            f'fill="{CORES["tinta"]}">{_esc(linha)}</text>')
        y += 30
    partes.append(
        f'<line x1="{cx-70}" y1="{y-14}" x2="{cx+70}" y2="{y-14}" '
        f'stroke="{CORES["mostarda"]}" stroke-width="3"/>'
        f'<text x="{cx}" y="{y+14}" text-anchor="middle" '
        f'font-family="Georgia,serif" font-size="17" fill="{CORES["tinta"]}">'
        f'Peso líquido {_esc(peso_formatado(produto))}</text>'
        f'<text x="{cx}" y="{altura-22}" text-anchor="middle" font-size="11" '
        f'letter-spacing="2" fill="{cor}">PRODUTO ARTESANAL · EXEMPLO</text></svg>')
    return "".join(partes)


def rotulo_verso_svg(produto, largura=360, altura=240):
    """Verso: ingredientes, alergênicos, conservação, lote, validade, produtor."""
    cor = _texto(produto.get("cor")) or CORES["terracota"]
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", cor):
        cor = CORES["terracota"]
    produtor = produto.get("produtor") or {}
    ingredientes = produto.get("ingredientes") or []
    alergenos = produto.get("alergenos") or []
    linhas = [("INGREDIENTES", ", ".join(_texto(i) for i in ingredientes) + ".")]
    if alergenos:
        linhas.append(("ALÉRGICOS", "Contém " + ", ".join(
            _texto(a) for a in alergenos) + "."))
    if _texto(produto.get("conservacao")):
        linhas.append(("CONSERVAÇÃO", _texto(produto.get("conservacao"))))
    linhas.append(("LOTE / VALIDADE",
                   f"Lote {_texto(produto.get('lote'))} · válido até "
                   f"{_texto(produto.get('validade'))}"))
    linhas.append(("PRODUTOR", _texto(produtor.get("nome")) + (
        " — " + _texto(produtor.get("endereco"))
        if _texto(produtor.get("endereco")) else "")))
    partes = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" '
              f'height="{altura}" viewBox="0 0 {largura} {altura}" '
              f'role="img" aria-label="Verso do rótulo">']
    partes += _moldura(largura, altura, cor)
    y = 32
    for titulo, corpo in linhas:
        partes.append(
            f'<text x="28" y="{y}" font-size="10.5" font-weight="bold" '
            f'letter-spacing="2" fill="{cor}">{_esc(titulo)}</text>')
        y += 14
        for linha in _quebrar(corpo, 56)[:3]:
            partes.append(
                f'<text x="28" y="{y}" font-family="Georgia,serif" '
                f'font-size="12.5" fill="{CORES["tinta"]}">{_esc(linha)}</text>')
            y += 14
        y += 5
        if y > altura - 34:
            break
    partes.append(
        f'<text x="{largura//2}" y="{altura-16}" text-anchor="middle" '
        f'font-size="10" fill="{cor}">Dados fictícios de exemplo — confira '
        f'a legislação vigente.</text></svg>')
    return "".join(partes)


def _grade_orientacao(rotulo_w, rotulo_h, folha_w, folha_h, margem, sangria,
                      espacamento):
    util_w = folha_w - 2 * margem
    util_h = folha_h - 2 * margem
    passo_w = rotulo_w + 2 * sangria + espacamento
    passo_h = rotulo_h + 2 * sangria + espacamento
    if util_w <= 0 or util_h <= 0:
        return 0, 0
    colunas = int((util_w + espacamento) // passo_w)
    linhas = int((util_h + espacamento) // passo_h)
    return max(colunas, 0), max(linhas, 0)


def grade_impressao(largura_mm, altura_mm, margem_mm=10.0, sangria_mm=3.0,
                    espacamento_mm=4.0, folha_mm=FOLHA_A4_MM):
    """Quantos rótulos cabem numa folha A4, testando retrato e paisagem.

    A sangria entra como respiro de corte em volta de cada rótulo; o
    aproveitamento compara a área dos rótulos com a área total da folha.
    """
    valores = (largura_mm, altura_mm, margem_mm, sangria_mm, espacamento_mm)
    if any(not isinstance(v, (int, float)) or isinstance(v, bool)
           or not math.isfinite(v) for v in valores):
        raise ErroRotulo("medidas da grade precisam ser números")
    if largura_mm <= 0 or altura_mm <= 0:
        raise ErroRotulo("largura e altura do rótulo precisam ser positivas")
    if min(margem_mm, sangria_mm, espacamento_mm) < 0:
        raise ErroRotulo("margem, sangria e espaçamento não podem ser negativos")
    melhor = None
    for orientacao, (folha_w, folha_h) in (
            ("retrato", folha_mm), ("paisagem", (folha_mm[1], folha_mm[0]))):
        colunas, linhas = _grade_orientacao(
            largura_mm, altura_mm, folha_w, folha_h, margem_mm, sangria_mm,
            espacamento_mm)
        total = colunas * linhas
        if melhor is None or total > melhor["total"]:
            area_rotulos = total * largura_mm * altura_mm
            melhor = {
                "folha": "A4", "orientacao": orientacao,
                "folha_mm": [folha_w, folha_h],
                "rotulo_mm": [largura_mm, altura_mm],
                "margem_mm": margem_mm, "sangria_mm": sangria_mm,
                "espacamento_mm": espacamento_mm,
                "colunas": colunas, "linhas": linhas, "total": total,
                "aproveitamento_pct": round(
                    100.0 * area_rotulos / (folha_w * folha_h), 1),
                "area_util_mm2": round(
                    (folha_w - 2 * margem_mm) * (folha_h - 2 * margem_mm), 1),
            }
    if melhor["total"] == 0:
        raise ErroRotulo("o rótulo não cabe na folha A4 com essas margens")
    return melhor


def processar(dados):
    """Comando principal: valida, desenha frente/verso e calcula a grade."""
    if not isinstance(dados, dict):
        raise ErroRotulo("entrada precisa ser um objeto JSON")
    produto = dados.get("produto", dados)
    impressao = dados.get("impressao") or {}
    if not isinstance(impressao, dict):
        raise ErroRotulo("impressao precisa ser um objeto JSON")
    frente = rotulo_frente_svg(produto)
    verso = rotulo_verso_svg(produto)
    grade = grade_impressao(
        float(impressao.get("largura_mm", 80)), float(impressao.get("altura_mm", 50)),
        float(impressao.get("margem_mm", 10)), float(impressao.get("sangria_mm", 3)),
        float(impressao.get("espacamento_mm", 4)))
    return {
        "produto": _texto((produto or {}).get("nome")),
        "validacao": validar(produto),
        "frente_svg": frente, "verso_svg": verso, "grade": grade,
        "aviso": "Dados fictícios de exemplo; a conferência de campos não "
                 "substitui a legislação de rotulagem vigente.",
    }


PRODUTOS_DEMO = [
    {"nome": "Geleia de Jabuticaba", "marca": "Quintal da Vó Lina",
     "peso_liquido": {"valor": 240, "unidade": "g"},
     "ingredientes": ["jabuticaba", "açúcar mascavo", "suco de limão"],
     "alergenos": [], "conservacao": "Após aberto, manter refrigerado e "
     "consumir em 30 dias.", "validade": "2027-06-30", "lote": "GJ-2026-014",
     "produtor": {"nome": "Quintal da Vó Lina (fictício)",
                  "endereco": "Estrada do Pomar, 123 — Vila Exemplo/SP"},
     "cor": "#7a3049", "preco": "R$ 18,00"},
    {"nome": "Mel de Flor de Laranjeira", "marca": "Apiário Serra Clara",
     "peso_liquido": "500 g",
     "ingredientes": ["mel de abelhas"],
     "alergenos": [], "conservacao": "Guardar em local fresco, longe do sol.",
     "validade": "2028-01-31", "lote": "ML-2026-007",
     "produtor": {"nome": "Apiário Serra Clara (fictício)",
                  "endereco": "Sítio Boa Vista, km 4 — Serra Exemplo/MG"},
     "cor": "#b4552d", "preco": "R$ 32,00"},
    {"nome": "Pesto de Manjericão", "marca": "Horta da Praça",
     "peso_liquido": {"valor": 180, "unidade": "g"},
     "ingredientes": ["manjericão", "azeite", "castanha-de-caju",
                      "queijo parmesão", "alho", "sal"],
     "alergenos": ["castanha-de-caju", "leite"],
     "conservacao": "Manter refrigerado entre 2 °C e 8 °C.",
     "validade": "2027-03-15", "lote": "PE-2026-021",
     "produtor": {"nome": "Horta da Praça (fictício)",
                  "endereco": "Rua das Hortênsias, 45 — Cidade Exemplo/PR"},
     "cor": "#5c7247", "preco": "R$ 24,00"},
]


def demo():
    itens = []
    for produto in PRODUTOS_DEMO:
        resultado = processar({"produto": produto,
                               "impressao": {"largura_mm": 80, "altura_mm": 50}})
        itens.append({
            "nome": produto["nome"], "marca": produto["marca"],
            "peso": peso_formatado(produto), "preco": produto["preco"],
            "valido": resultado["validacao"]["valido"],
            "avisos": resultado["validacao"]["avisos"],
            "grade": resultado["grade"],
            "frente_svg_sha256": hashlib.sha256(
                resultado["frente_svg"].encode()).hexdigest()[:12],
            "verso_svg_sha256": hashlib.sha256(
                resultado["verso_svg"].encode()).hexdigest()[:12],
        })
    incompleto = validar({"nome": "Doce sem papelada"})
    return {"agente": "ara860", "referencia": DATA_REFERENCIA,
            "ficticio": True, "produtos": itens,
            "exemplo_incompleto_erros": incompleto["erros"]}


def grafico_svg():
    """Folha A4 com a grade 80×50 mm e barras de aproveitamento (determinístico)."""
    grade = grade_impressao(80, 50)
    folha_w, folha_h = grade["folha_mm"]
    escala = 1.28
    ox, oy = 40, 70
    largura, altura = 760, 560
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" '
         f'height="{altura}" viewBox="0 0 {largura} {altura}">',
         f'<rect width="{largura}" height="{altura}" fill="#f3e7cf"/>',
         f'<text x="40" y="40" font-family="Georgia,serif" font-size="24" '
         f'font-weight="bold" fill="{CORES["tinta"]}">Grade de impressão A4 '
         f'— rótulo 80×50 mm</text>',
         f'<rect x="{ox}" y="{oy}" width="{folha_w*escala:.1f}" '
         f'height="{folha_h*escala:.1f}" fill="#fffdf6" stroke="#8a6d4f" '
         f'stroke-width="2"/>']
    margem = grade["margem_mm"] * escala
    passo_x = (80 + 2 * grade["sangria_mm"] + grade["espacamento_mm"]) * escala
    passo_y = (50 + 2 * grade["sangria_mm"] + grade["espacamento_mm"]) * escala
    sangria = grade["sangria_mm"] * escala
    for linha in range(grade["linhas"]):
        for coluna in range(grade["colunas"]):
            x = ox + margem + coluna * passo_x + sangria
            y = oy + margem + linha * passo_y + sangria
            p.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{80*escala:.1f}" '
                f'height="{50*escala:.1f}" rx="8" fill="{CORES["papel"]}" '
                f'stroke="{CORES["terracota"]}" stroke-width="1.6"/>'
                f'<circle cx="{x+80*escala/2:.1f}" cy="{y+20:.1f}" r="9" '
                f'fill="none" stroke="{CORES["verde"]}" stroke-width="2"/>'
                f'<text x="{x+80*escala/2:.1f}" y="{y+44:.1f}" '
                f'text-anchor="middle" font-family="Georgia,serif" '
                f'font-size="11.5" fill="{CORES["tinta"]}">Geleia de '
                f'Jabuticaba</text>'
                f'<text x="{x+80*escala/2:.1f}" y="{y+59:.1f}" '
                f'text-anchor="middle" font-size="11" '
                f'fill="{CORES["terracota"]}">240 g</text>')
    bx = ox + folha_w * escala + 46
    p.append(f'<text x="{bx:.0f}" y="{oy+6}" font-family="Georgia,serif" '
             f'font-size="18" font-weight="bold" fill="{CORES["tinta"]}">'
             f'Aproveitamento</text>')
    y = oy + 40
    for rot_w, rot_h in ((80, 50), (70, 50), (50, 50)):
        g = grade_impressao(rot_w, rot_h)
        p.append(
            f'<text x="{bx:.0f}" y="{y}" font-size="13" fill="{CORES["tinta"]}">'
            f'{rot_w}×{rot_h} mm · {g["total"]} por folha ({g["orientacao"]})</text>'
            f'<rect x="{bx:.0f}" y="{y+8}" width="200" height="18" rx="4" '
            f'fill="#e2d3ae"/>'
            f'<rect x="{bx:.0f}" y="{y+8}" '
            f'width="{200*g["aproveitamento_pct"]/100:.1f}" height="18" rx="4" '
            f'fill="{CORES["verde"]}"/>'
            f'<text x="{bx+208:.0f}" y="{y+22}" font-size="13" '
            f'fill="{CORES["tinta"]}">{g["aproveitamento_pct"]}%</text>')
        y += 64
    p.append(
        f'<text x="{bx:.0f}" y="{y+16}" font-size="12.5" fill="{CORES["tinta"]}">'
        f'Margem 10 mm · sangria 3 mm · respiro 4 mm.</text>'
        f'<text x="40" y="{altura-18}" font-size="12" fill="{CORES["terracota"]}">'
        f'ARA 860 · dados fictícios de exemplo</text></svg>')
    return "".join(p)
