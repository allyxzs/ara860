import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import core
from .web import PAGINA

PORTA = 8600


def fazer_handler(porta=PORTA):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _enviar(self, codigo, corpo, tipo="application/json; charset=utf-8"):
            dados = corpo.encode("utf-8") if isinstance(corpo, str) else corpo
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(dados)))
            self.end_headers()
            self.wfile.write(dados)

        def _json(self, codigo, obj):
            self._enviar(codigo, json.dumps(obj, ensure_ascii=False))

        def do_GET(self):
            try:
                if self.path == "/":
                    self._enviar(200, PAGINA, "text/html; charset=utf-8")
                elif self.path == "/api/health":
                    self._json(200, {"ok": True, "agente": "ara860",
                                     "porta": porta})
                elif self.path == "/api/demo":
                    self._json(200, core.demo())
                else:
                    self._json(404, {"erro": "rota não encontrada"})
            except core.ErroRotulo as e:
                self._json(400, {"erro": str(e)})

        def do_POST(self):
            if self.path != "/api/rotulo":
                return self._json(404, {"erro": "rota não encontrada"})
            try:
                tamanho = int(self.headers.get("Content-Length") or 0)
                if tamanho > 65536:
                    raise core.ErroRotulo("corpo grande demais")
                corpo = json.loads(self.rfile.read(tamanho) or b"{}")
                self._json(200, core.processar(corpo))
            except (ValueError, TypeError) as e:
                self._json(400, {"erro": str(e)})

    return Handler


def servir(porta=PORTA):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), fazer_handler(porta))
    print(f"ARA 860 Rótulos & Etiquetas em http://127.0.0.1:{porta} (Ctrl+C sai)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.server_close()
