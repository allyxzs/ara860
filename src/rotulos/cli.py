import argparse
import json
import os
import sys

from . import __version__, core
from .server import servir


def _imprimir_resultado(r):
    v, g = r["validacao"], r["grade"]
    print(f"Produto: {r['produto'] or '(sem nome)'}")
    if v["valido"]:
        print("  ✓ campos obrigatórios completos "
              f"({', '.join(v['campos_obrigatorios'])})")
    for erro in v["erros"]:
        print(f"  ✗ {erro}")
    for aviso in v["avisos"]:
        print(f"  ⚠ {aviso}")
    print(f"  Grade A4 ({g['orientacao']}): {g['colunas']} × {g['linhas']} "
          f"= {g['total']} rótulos/folha · aproveitamento "
          f"{g['aproveitamento_pct']}% (margem {g['margem_mm']} mm, "
          f"sangria {g['sangria_mm']} mm, respiro {g['espacamento_mm']} mm)")
    print(f"  SVG frente {len(r['frente_svg'])} bytes · "
          f"verso {len(r['verso_svg'])} bytes")
    print(f"  {r['aviso']}")


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="ara860",
        description="ARA 860 Rótulos & Etiquetas — identidade para "
                    "produtos artesanais, 100% local.")
    p.add_argument("--version", action="version",
                   version=f"ARA 860 Rótulos & Etiquetas {__version__}")
    sub = p.add_subparsers(dest="comando")
    sub.add_parser("demo", help="demonstração determinística offline "
                                "(produtos fictícios)")
    g = sub.add_parser("grafico", help="gera o SVG da grade A4 da demo")
    g.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
    s = sub.add_parser("serve", help="prateleira da mercearia em 127.0.0.1:8600")
    s.add_argument("--porta", type=int, default=8600)
    ro = sub.add_parser("rotulo", help="valida e desenha o rótulo de um JSON")
    ro.add_argument("arquivo", help="JSON com produto e impressao")
    ro.add_argument("--json", action="store_true",
                    help="imprime o resultado completo (com os SVGs)")
    ro.add_argument("--saida-dir", help="grava frente.svg e verso.svg aqui")
    args = p.parse_args(argv)
    try:
        if args.comando in (None, "demo"):
            d = core.demo()
            print(f"ARA 860 · Rótulos & Etiquetas — demo de "
                  f"{d['referencia']} (produtos fictícios de exemplo)")
            for item in d["produtos"]:
                g = item["grade"]
                print(f"  {item['nome']} ({item['marca']}) · {item['peso']} · "
                      f"{item['preco']} · válido: "
                      f"{'sim' if item['valido'] else 'não'} · grade A4 "
                      f"{g['orientacao']} {g['colunas']}×{g['linhas']}="
                      f"{g['total']}/folha ({g['aproveitamento_pct']}%) · "
                      f"frente #{item['frente_svg_sha256']} · "
                      f"verso #{item['verso_svg_sha256']}")
            print(f"  Exemplo incompleto gera "
                  f"{len(d['exemplo_incompleto_erros'])} erros de campo "
                  f"obrigatório.")
        elif args.comando == "grafico":
            pasta = os.path.dirname(os.path.abspath(args.arquivo))
            os.makedirs(pasta, exist_ok=True)
            with open(args.arquivo, "w", encoding="utf-8") as f:
                f.write(core.grafico_svg())
            print(f"gráfico escrito em {args.arquivo}")
        elif args.comando == "serve":
            servir(args.porta)
        elif args.comando == "rotulo":
            with open(args.arquivo, encoding="utf-8") as f:
                dados = json.load(f)
            r = core.processar(dados)
            if args.saida_dir:
                os.makedirs(args.saida_dir, exist_ok=True)
                for nome, svg in (("frente.svg", r["frente_svg"]),
                                  ("verso.svg", r["verso_svg"])):
                    with open(os.path.join(args.saida_dir, nome), "w",
                              encoding="utf-8") as f:
                        f.write(svg)
                print(f"SVGs gravados em {args.saida_dir}/frente.svg e "
                      f"{args.saida_dir}/verso.svg")
            if args.json:
                print(json.dumps(r, ensure_ascii=False, indent=2))
            else:
                _imprimir_resultado(r)
            return 0 if r["validacao"]["valido"] else 1
    except (core.ErroRotulo, OSError, ValueError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 2
    return 0
