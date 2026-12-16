import json
import os
import sys
import threading
import unittest
import urllib.request
import xml.etree.ElementTree as ET
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from rotulos import core  # noqa: E402
from rotulos.cli import main  # noqa: E402
from rotulos.server import fazer_handler  # noqa: E402

PRODUTO = core.PRODUTOS_DEMO[0]


class TestValidacao(unittest.TestCase):
    def test_produtos_demo_validos(self):
        for produto in core.PRODUTOS_DEMO:
            v = core.validar(produto)
            self.assertTrue(v["valido"], v)
            self.assertEqual(v["avisos"], [])

    def test_incompleto_lista_erros(self):
        v = core.validar({"nome": "Doce sem papelada"})
        self.assertFalse(v["valido"])
        self.assertEqual(len(v["erros"]), 5)

    def test_peso_texto_e_objeto(self):
        self.assertEqual(core.peso_formatado({"peso_liquido": "500 g"}), "500 g")
        self.assertEqual(core.peso_formatado(
            {"peso_liquido": {"valor": 1.5, "unidade": "kg"}}), "1,5 kg")
        self.assertEqual(core.peso_formatado({"peso_liquido": "muito"}), "")

    def test_validade_vencida_vira_aviso(self):
        produto = dict(PRODUTO, validade="2020-01-01")
        v = core.validar(produto)
        self.assertTrue(v["valido"])
        self.assertTrue(any("validade" in a for a in v["avisos"]))

    def test_avisos_de_campos_opcionais(self):
        produto = {k: v for k, v in PRODUTO.items()
                   if k not in ("conservacao", "alergenos")}
        produto["produtor"] = {"nome": "Alguém"}
        avisos = core.validar(produto)["avisos"]
        self.assertEqual(len(avisos), 3)


class TestSvg(unittest.TestCase):
    def test_frente_contem_nome_e_peso(self):
        svg = core.rotulo_frente_svg(PRODUTO)
        ET.fromstring(svg)
        self.assertIn("Geleia de Jabuticaba", svg)
        self.assertIn("240 g", svg)

    def test_verso_contem_obrigatorios(self):
        svg = core.rotulo_verso_svg(core.PRODUTOS_DEMO[2])
        ET.fromstring(svg)
        for trecho in ("INGREDIENTES", "ALÉRGICOS", "castanha-de-caju",
                       "PE-2026-021", "2027-03-15", "Horta da Praça"):
            self.assertIn(trecho, svg)

    def test_svg_escapa_html(self):
        produto = dict(PRODUTO, nome="<script>alert(1)</script>")
        svg = core.rotulo_frente_svg(produto)
        self.assertNotIn("<script>", svg)
        ET.fromstring(svg)

    def test_cor_invalida_cai_no_padrao(self):
        svg = core.rotulo_frente_svg(dict(PRODUTO, cor="vermelho;hack"))
        self.assertIn(core.CORES["terracota"], svg)


class TestGrade(unittest.TestCase):
    def test_grade_80x50(self):
        g = core.grade_impressao(80, 50)
        self.assertEqual((g["orientacao"], g["colunas"], g["linhas"],
                          g["total"]), ("paisagem", 3, 3, 9))
        self.assertEqual(g["aproveitamento_pct"], 57.7)

    def test_grade_quadrada_retrato(self):
        g = core.grade_impressao(50, 50)
        self.assertEqual((g["orientacao"], g["total"]), ("retrato", 12))

    def test_sem_sangria_cabe_mais_ou_igual(self):
        com = core.grade_impressao(80, 50, sangria_mm=3)["total"]
        sem = core.grade_impressao(80, 50, sangria_mm=0, espacamento_mm=0,
                                   margem_mm=0)["total"]
        self.assertGreater(sem, com)

    def test_grade_erros(self):
        for args in ((0, 50), (80, -1), (500, 500)):
            with self.assertRaises(core.ErroRotulo):
                core.grade_impressao(*args)
        with self.assertRaises(core.ErroRotulo):
            core.grade_impressao(80, 50, margem_mm=-1)


class TestDemoGraficoCli(unittest.TestCase):
    def test_demo_deterministica_e_ficticia(self):
        self.assertEqual(core.demo(), core.demo())
        d = core.demo()
        self.assertTrue(d["ficticio"])
        self.assertEqual(len(d["produtos"]), 3)
        self.assertTrue(all(p["valido"] for p in d["produtos"]))

    def test_grafico_deterministico(self):
        self.assertEqual(core.grafico_svg(), core.grafico_svg())
        ET.fromstring(core.grafico_svg())
        self.assertIn("9 por folha", core.grafico_svg())

    def test_processar_exemplo(self):
        caminho = os.path.join(os.path.dirname(__file__), "..",
                               "exemplo", "produto.json")
        with open(caminho, encoding="utf-8") as f:
            r = core.processar(json.load(f))
        self.assertTrue(r["validacao"]["valido"])
        self.assertEqual(r["grade"]["total"], 9)

    def test_cli_demo_e_rotulo(self):
        self.assertEqual(main(["demo"]), 0)
        caminho = os.path.join(os.path.dirname(__file__), "..",
                               "exemplo", "produto.json")
        self.assertEqual(main(["rotulo", caminho]), 0)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), fazer_handler(8600))
        cls.porta = cls.servidor.server_address[1]
        cls.fio = threading.Thread(target=cls.servidor.serve_forever,
                                   daemon=True)
        cls.fio.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()

    def _get(self, rota):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.porta}{rota}", timeout=5) as r:
            return r.status, r.read().decode("utf-8")

    def test_health(self):
        codigo, corpo = self._get("/api/health")
        self.assertEqual(codigo, 200)
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara860", "porta": 8600})

    def test_pagina_prateleira(self):
        codigo, corpo = self._get("/")
        self.assertEqual(codigo, 200)
        for trecho in ("ARA 860", "prateleira", "Geleia de Jabuticaba",
                       "etiqueta", "Caderneta"):
            self.assertIn(trecho, corpo)

    def test_demo_e_post_rotulo(self):
        _, corpo = self._get("/api/demo")
        self.assertEqual(json.loads(corpo)["agente"], "ara860")
        dados = json.dumps({"produto": PRODUTO}).encode()
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/rotulo", data=dados,
            headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as r:
            resultado = json.loads(r.read())
        self.assertTrue(resultado["validacao"]["valido"])
        self.assertIn("<svg", resultado["frente_svg"])
        self.assertEqual(resultado["grade"]["total"], 9)


if __name__ == "__main__":
    unittest.main()
