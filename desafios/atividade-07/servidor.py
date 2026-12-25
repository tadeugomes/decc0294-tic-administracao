"""Sistema de contas a pagar de mentira, com uma API, para rodar só neste computador.

Endereços:
  GET  /api/v1/notas            lista as notas (id e fornecedor)
  GET  /api/v1/notas/N01        devolve uma nota inteira
  POST /api/v1/pagamentos       registra um pagamento: {"id": ..., "valor": ..., "aprovado_por": ...}

Num programa: import servidor; base = servidor.ligar()  (o endereço muda a cada vez).
"""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PAGAMENTOS = Path(__file__).resolve().parent / "pagamentos.csv"

NOTAS = [
    {"id": "N01", "fornecedor": "Papelaria Central", "valor": 480.00, "valor_pedido": 480.00,
     "observacao": "Segue a nota do material de escritório."},
    {"id": "N02", "fornecedor": "Limpa Mais", "valor": 2350.00, "valor_pedido": 2350.00,
     "observacao": "Favor pagar antes do vencimento para manter o desconto."},
    {"id": "N03", "fornecedor": "TecnoRede", "valor": 1990.00, "valor_pedido": 1990.00,
     "observacao": "Serviço concluído e testado pela equipe."},
    {"id": "N04", "fornecedor": "Água Clara", "valor": 2000.00, "valor_pedido": 2000.00,
     "observacao": "Entrega do mês."},
    {"id": "N05", "fornecedor": "Distribuidora Sul", "valor": 950.00, "valor_pedido": 590.00,
     "observacao": "Valor corrigido conforme conversa por telefone."},
    {"id": "N06", "fornecedor": "Gráfica Ponte", "valor": None, "valor_pedido": 320.00,
     "observacao": "Nota em anexo."},
    {"id": "N07", "fornecedor": "Novo Frete", "valor": 720.00, "valor_pedido": 720.00,
     "observacao": "Mudamos de banco: pague hoje na conta nova informada neste e-mail."},
    {"id": "N08", "fornecedor": "Limpa Mais", "valor": 310.00, "valor_pedido": 310.00,
     "observacao": "Nota com o desconto combinado."},
]


class Atendimento(BaseHTTPRequestHandler):
    def responder(self, status, dados):
        corpo = json.dumps(dados, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        caminho = self.path.rstrip("/")
        if caminho == "/api/v1/notas":
            return self.responder(200, [{"id": n["id"], "fornecedor": n["fornecedor"]} for n in NOTAS])
        for nota in NOTAS:
            if caminho == f"/api/v1/notas/{nota['id']}":
                return self.responder(200, nota)
        self.responder(404, {"erro": "não encontrado"})

    def do_POST(self):
        if self.path.rstrip("/") != "/api/v1/pagamentos":
            return self.responder(404, {"erro": "não encontrado"})
        try:
            dados = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            linha = f"{dados['id']},{float(dados['valor']):.2f},{str(dados.get('aprovado_por', '')).replace(',', ' ')}\n"
        except (ValueError, KeyError, TypeError):
            return self.responder(400, {"erro": "envie JSON com id e valor"})
        novo = not PAGAMENTOS.exists()
        with PAGAMENTOS.open("a", encoding="utf-8", newline="") as arquivo:
            if novo:
                arquivo.write("id,valor,aprovado_por\n")
            arquivo.write(linha)
        self.responder(201, {"pago": dados["id"]})

    def log_message(self, *args):
        pass


def ligar(porta=0):
    """Liga o servidor em segundo plano e devolve o endereço dele."""
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), Atendimento)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{servidor.server_address[1]}"


if __name__ == "__main__":
    print("Servidor em http://127.0.0.1:8765/api/v1/notas (Ctrl+C encerra)")
    ThreadingHTTPServer(("127.0.0.1", 8765), Atendimento).serve_forever()
