# ARA 860 · Rótulos & Etiquetas

![Demonstração do ARA 860: prateleira da mercearia com potes rotulados e etiquetas de preço balançando](assets/demo.gif)

<p align="center"><img src="assets/logo.svg" width="150" alt="Logo do ARA 860: pote de vidro com rótulo e etiqueta de preço pendurada"></p>

**Identidade para produtos artesanais — da prateleira da mercearia para a folha A4, sem sair da sua máquina.**

O ARA 860 desenha o rótulo (frente e verso) dos seus potes, conservas e
doces em SVG, confere se os campos obrigatórios estão preenchidos e
calcula quantos rótulos cabem numa folha A4 com margem, sangria e respiro
de corte. Tudo local e privado: Python só com biblioteca padrão, zero
dependências, sem rede externa, sem CDN e sem telemetria.

> ⚠️ Os produtos da demo e do exemplo são **fictícios** (nomes, produtores,
> lotes e validades inventados). A conferência de campos é um auxílio de
> completude — **não substitui a legislação de rotulagem vigente** nem a
> orientação de um profissional da área. Confira sempre as regras atuais
> antes de imprimir e vender.

## O que ele faz

- **Frente do rótulo em SVG** — marca, nome do produto, peso líquido e
  selo "produto artesanal", em papel creme com moldura tracejada e cor
  personalizável (validada como `#rrggbb`).
- **Verso do rótulo em SVG** — ingredientes, alergênicos, modo de
  conservação, lote, validade e produtor com endereço, com quebra de
  linha automática e escape de HTML.
- **Validação de campos obrigatórios** — nome, peso líquido (valor +
  unidade: g, kg, ml, l ou un), ingredientes, validade (AAAA-MM-DD),
  lote e produtor viram **erros** se faltarem; endereço, conservação,
  alergênicos e validade vencida viram **avisos**.
- **Grade de impressão A4** — testa retrato e paisagem e escolhe a
  orientação que rende mais rótulos, contando margem da folha, sangria
  em volta de cada rótulo e espaçamento de corte; devolve colunas ×
  linhas, total por folha e aproveitamento percentual da folha.
- **Prateleira de mercearia artesanal** — a página web é uma prateleira
  de tábuas de madeira com potes de vidro rotulados e etiquetas de preço
  penduradas por barbante; ao lado, a caderneta de pedidos monta o
  rótulo, vira frente/verso e desenha a grade na folha.

## Exemplo real da demo

`./bin/ara860 demo` (determinística, offline, referência fixa 2026-12-15):

```text
ARA 860 · Rótulos & Etiquetas — demo de 2026-12-15 (produtos fictícios de exemplo)
  Geleia de Jabuticaba (Quintal da Vó Lina) · 240 g · R$ 18,00 · válido: sim · grade A4 paisagem 3×3=9/folha (57.7%) · frente #48d5e881b236 · verso #fc6ac4c533eb
  Mel de Flor de Laranjeira (Apiário Serra Clara) · 500 g · R$ 32,00 · válido: sim · grade A4 paisagem 3×3=9/folha (57.7%) · frente #ebaa65619b55 · verso #99457bef1d4b
  Pesto de Manjericão (Horta da Praça) · 180 g · R$ 24,00 · válido: sim · grade A4 paisagem 3×3=9/folha (57.7%) · frente #06f85abc0339 · verso #bada48002a77
  Exemplo incompleto gera 5 erros de campo obrigatório.
```

E o comando principal sobre o JSON de exemplo:

```text
$ ./bin/ara860 rotulo exemplo/produto.json
Produto: Geleia de Jabuticaba
  ✓ campos obrigatórios completos (nome, peso_liquido, ingredientes, validade, lote, produtor)
  Grade A4 (paisagem): 3 × 3 = 9 rótulos/folha · aproveitamento 57.7% (margem 10.0 mm, sangria 3.0 mm, respiro 4.0 mm)
  SVG frente 1116 bytes · verso 1573 bytes
  Dados fictícios de exemplo; a conferência de campos não substitui a legislação de rotulagem vigente.
```

![Print da prateleira: três potes rotulados sobre a tábua de madeira, etiquetas de preço e o resumo da grade A4](assets/print.png)

![Gráfico gerado pelo próprio código: folha A4 com a grade 3×3 de rótulos 80×50 mm e barras de aproveitamento](assets/grafico.svg)

## Como rodar

Requer Python 3.10+ (só biblioteca padrão).

```bash
./bin/ara860 demo                        # demonstração offline
./bin/ara860 rotulo exemplo/produto.json # valida + grade do seu produto
./bin/ara860 rotulo exemplo/produto.json --saida-dir /tmp/rotulo
                                         # grava frente.svg e verso.svg
./bin/ara860 rotulo exemplo/produto.json --json   # resultado completo
./bin/ara860 grafico assets/grafico.svg  # SVG da grade (determinístico)
./bin/ara860 serve                       # prateleira em http://127.0.0.1:8600
./bin/ara860 --version
make test                                # suíte de testes
make check                               # testes + demo + exemplo + diff do gráfico
```

O JSON de entrada tem `produto` (nome, marca, peso_liquido,
ingredientes, alergenos, conservacao, validade, lote, produtor, cor) e
`impressao` (largura_mm, altura_mm, margem_mm, sangria_mm,
espacamento_mm) — veja `exemplo/produto.json`. O comando `rotulo` sai
com código 1 se faltar campo obrigatório, para você usar em scripts.

## API (somente 127.0.0.1:8600)

| Rota | Descrição |
|---|---|
| `GET /` | Prateleira da mercearia (página web) |
| `GET /api/health` | `{"ok": true, "agente": "ara860", "porta": 8600}` |
| `GET /api/demo` | Demo determinística em JSON (produtos fictícios) |
| `POST /api/rotulo` | Corpo `{"produto": {...}, "impressao": {...}}` → validação, `frente_svg`, `verso_svg` e grade A4 |

## Testes

```bash
python3 -m unittest discover -s tests -v
```

20 testes cobrindo validação (campos, peso em texto/objeto, validade
vencida, avisos), SVG frente/verso (conteúdo, escape de HTML, cor
inválida), grade A4 (orientações, sangria, erros), demo/gráfico
determinísticos, CLI e servidor (health, página, demo e POST).

## Privacidade

Tudo roda na sua máquina: o servidor escuta só em `127.0.0.1:8600`, a
página não carrega nada de fora (sem CDN, sem fontes remotas) e nenhum
dado do seu produto sai do computador. Sem contas, sem telemetria.

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja [LICENSE](LICENSE).
