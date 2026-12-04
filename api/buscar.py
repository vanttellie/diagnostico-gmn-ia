from http.server import BaseHTTPRequestHandler
import json
import os
import requests

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            body = json.loads(self.rfile.read(content_length).decode('utf-8'))

            nome = body.get('nome', '').strip()
            cidade = body.get('cidade', '').strip()

            if not nome or not cidade:
                self._send_json(400, {"error": "Informe o nome da empresa e a cidade."})
                return

            api_key = os.environ.get('SERPER_API_KEY')
            headers = {
                'X-API-KEY': api_key,
                'Content-Type': 'application/json'
            }
            payload = {
                "q": f"{nome} {cidade}",
                "gl": "br",
                "hl": "pt-br"
            }

            resp = requests.post("https://google.serper.dev/places", headers=headers, json=payload, timeout=10)
            data = resp.json()

            places = data.get("places", [])[:5]
            resultados = []

            for p in places:
                resultados.append({
                    "name": p.get("title", nome),
                    "address": p.get("address", cidade),
                    "category": p.get("category", "Negócio Local"),
                    "rating": p.get("rating", 0),
                    "reviews": p.get("ratingCount", 0),
                    "website": p.get("website", ""),
                    "phone": p.get("phoneNumber", "")
                })

            self._send_json(200, {"results": resultados})

        except Exception as e:
            self._send_json(500, {"error": str(e)})

    def _send_json(self, status, data):
        self.send_response(status)
        self.send_header('Content-type', 'application/json; charset=utf-8')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))