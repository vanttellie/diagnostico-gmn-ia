# Diagnóstico Google Meu Negócio & IAs

Ferramenta web desenvolvida para analisar em tempo real a presença digital de negócios locais no **Google Maps (Google Meu Negócio)** e o nível de prontidão para recomendações em **Inteligências Artificiais** (como ChatGPT, Gemini e Google IA).

🔗 **Acesse o projeto online:** [diagnostico.ellenpriscila.com.br](https://diagnostico.ellenpriscila.com.br)

---

## Funcionalidades

- **Busca real no Google Maps:** consulta empresas locais por nome e cidade retornando endereço, categoria, nota, volume de avaliações e status do site.
- **Confirmação em 1 clique:** evita análises incorretas de negócios com nomes parecidos e oferece um fluxo específico para empresas ainda não cadastradas no Google.
- **Análise inteligente com IA:** calcula uma pontuação geral (0 a 100), subnotas de *Google Meu Negócio* e *Prontidão para IAs*, além de listar 3 gargalos críticos e uma ação rápida personalizada.
- **Captura automática de leads:** registra os diagnósticos realizados em uma planilha do Google Sheets via webhook.
- **Conversão direta:** botões de ação com mensagens dinâmicas pré-preenchidas para o WhatsApp contendo o nome da empresa e a nota obtida.

---

## Tecnologias Utilizadas

- **Frontend:** HTML5, CSS3 (Mobile-first, Dark Mode) e JavaScript Vanilla
- **Backend:** Python (Serverless Functions)
- **Hospedagem & Deploy:** Vercel
- **APIs & Integrações:**
  - [Serper.dev](https://serper.dev) (consulta de dados reais do Google Places)
  - [Google Gemini API](https://aistudio.google.com) (geração do diagnóstico estruturado em JSON)
  - Google Apps Script + Google Sheets (armazenamento de leads)