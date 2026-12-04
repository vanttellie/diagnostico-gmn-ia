from http.server import BaseHTTPRequestHandler
import json
import os
import requests

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            body = json.loads(self.rfile.read(content_length).decode('utf-8'))

            empresa = body.get('name', 'Sua Empresa')
            cidade = body.get('cidade', '')
            not_found = body.get('notFound', False)
            rating = body.get('rating', 0)
            reviews = body.get('reviews', 0)
            website = body.get('website', '')
            category = body.get('category', 'Negócio Local')

            gemini_key = os.environ.get('GEMINI_API_KEY')
            sheets_url = os.environ.get('SHEETS_WEBHOOK_URL')

            # Monta o prompt para o Gemini
            prompt = f"""
Você é um especialista em SEO Local (Google Meu Negócio) e visibilidade em IAs (ChatGPT, Gemini, Google IA) da agência Ellen Priscila Dev.
Analise os dados reais abaixo de uma empresa local e retorne APENAS um JSON válido, sem markdown.

Dados da empresa:
- Nome: {empresa}
- Cidade: {cidade}
- Categoria: {category}
- Encontrada no Google Maps?: {"NÃO (empresa invisível no Google)" if not_found else "SIM"}
- Nota no Google: {rating}
- Quantidade de avaliações: {reviews}
- Site cadastrado: {website if website else "NENHUM"}

Regras de avaliação:
1. Se não foi encontrada no Google Maps, a nota geral deve ser entre 10 e 20.
2. Se o site for vazio ou for um link de Instagram/Linktree/WhatsApp, penalize bastante a nota de Prontidão para IAs (aiScore), pois IAs precisam de um site próprio estruturado para recomendar a empresa.
3. Na "quickAction", seja direto e consultivo: oriente o próximo passo e deixe claro que a Ellen Priscila Dev pode fazer isso por ele (criação/otimização do Google Meu Negócio ou criação de um site profissional com prévia gratuita).

Retorne EXATAMENTE neste formato JSON:
{{
  "score": 45,
  "gmnScore": 55,
  "aiScore": 35,
  "status": "CRÍTICO" | "ATENÇÃO" | "BOM",
  "bottlenecks": [
    {{
      "title": "Título curto do gargalo 1",
      "desc": "Explicação objetiva de 1 a 2 frases do impacto disso no Google e nas IAs."
    }},
    {{
      "title": "Título curto do gargalo 2",
      "desc": "Explicação objetiva de 1 a 2 frases."
    }},
    {{
      "title": "Título curto do gargalo 3",
      "desc": "Explicação objetiva de 1 a 2 frases."
    }}
  ],
  "quickAction": "Texto de 2 a 3 frases com a ação rápida recomendada, convidando para falar no WhatsApp ou pedir a prévia gratuita do site abaixo."
}}
"""

            gemini_url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={gemini_key}"
            gemini_payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {
                    "responseMimeType": "application/json",
                    "temperature": 0.4
                }
            }

            resp = requests.post(gemini_url, json=gemini_payload, timeout=20)
            gemini_data = resp.json()
            raw_text = gemini_data["candidates"][0]["content"]["parts"][0]["text"]
            analise = json.loads(raw_text)

            # Salva o lead no Google Sheets (se a URL estiver configurada)
            if sheets_url:
                try:
                    tem_site = "Sim" if website and "instagram.com" not in website.lower() else "Não / Só rede social"
                    if not_found:
                        tem_site = "Invisível no Google"
                    requests.post(sheets_url, json={
                        "empresa": empresa,
                        "cidade": cidade,
                        "nota": analise.get("score", 0),
                        "temSite": tem_site,
                        "siteUrl": website or "-"
                    }, timeout=4)
                except Exception:
                    pass  # Não trava o cliente se a planilha demorar

            self._send_json(200, analise)

        except Exception as e:
            self._send_json(500, {"error": str(e)})

    def _send_json(self, status, data):
        self.send_response(status)
        self.send_header('Content-type', 'application/json; charset=utf-8')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))