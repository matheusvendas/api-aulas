# Consumo e Criação de APIs em Python — Introdução à Ciência de Dados

Repositório prático desenvolvido para aulas de **Introdução à Ciência de Dados**, cobrindo toda a jornada do trabalho com APIs em Python: desde o **consumo de APIs públicas e autenticadas** em notebooks até a **criação da própria API com FastAPI**, integração com um **painel visual em Streamlit** e **deploy gratuito em nuvem (Vercel + Streamlit Community Cloud)**.

---

## Arquitetura Geral do Projeto

```text
Parte 1 (Notebook)  ──▶  API Aberta (IBGE)             [GET sem chave + json_normalize]
Parte 2 (Notebook)  ──▶  Serper + Groq IA              [POST + X-API-KEY + Bearer Token + .env]
Parte 3 (FastAPI)   ──▶  API Simples & API Regressão   [Endpoints, Query, Pydantic, HTTPException]
Parte 4 (Produto)   ──▶  Streamlit Cloud ──HTTPS──▶ FastAPI na Vercel (e consumo no Google Colab)
```

---

## Estrutura do Repositório

```text
Webscraping/
├── Aula_APIs_Intro_Ciencia_de_Dados.ipynb          # Notebook principal (Partes 1, 2 e consumo da Parte 3)
├── Aula_Web_Scraping_Intro_Ciencia_de_Dados.ipynb  # Notebook complementar de Web Scraping
├── exemplo_fastapi/
│   ├── main.py                                     # Esqueleto comentado para codar ao vivo em aula
│   └── gabarito.py                                 # Versão completa da API simples (números + média)
├── regressao_fastapi/
│   ├── main.py                                     # API de Regressão Linear (OLS, R², previsão, Pydantic)
│   └── requirements.txt                            # Dependência mínima (apenas `fastapi`) para a Vercel
├── app/
│   └── streamlit_app.py                            # Front-end interativo em Streamlit consumindo a API
├── RAF.md                                          # Roteiro completo da aula de FastAPI
├── GUIA_DEPLOY_VERCEL_STREAMLIT.md                 # Passo a passo detalhado de deploy na nuvem
├── requirements.txt                                # Dependências completas do projeto local / Streamlit Cloud
├── .gitignore                                      # Protege `.env`, `venv/` e arquivos temporários
└── .env                                            # (Local, não versionado) Chaves da Serper e Groq
```

---

## Configuração do Ambiente Local

### 1. Clonar e criar o ambiente virtual
```powershell
git clone https://github.com/SEU_USUARIO/SEU_REPOSITORIO.git
cd Webscraping

python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Configurar as chaves de API (`.env`)
Crie um arquivo `.env` na raiz do projeto (nunca suba este arquivo no GitHub):

```env
SERPER_API_KEY=sua_chave_da_serper_aqui
GROQ_API_KEY=sua_chave_da_groq_aqui
```

> **Onde gerar chaves gratuitas:** [serper.dev](https://serper.dev) e [console.groq.com](https://console.groq.com).

---

## Parte 1 e Parte 2 — Notebook (`Aula_APIs_Intro_Ciencia_de_Dados.ipynb`)

> **Compatibilidade com Google Colab:** as **Partes 1 e 2** funcionam 100% no Google Colab (usam apenas `requests` e `pandas`). No Colab, guarde suas chaves no menu **Secrets** (ícone de chave na barra lateral) ou carregue via `os.getenv`.

### Parte 1 — API Pública sem Autenticação (IBGE)
* **Objetivo:** coletar os municípios oficiais do Ceará via API de Localidades do IBGE.
* **Conceitos praticados:**
  * Requisição `GET` com `requests.get(url, timeout=15)` e validação de `status_code` / `raise_for_status()`.
  * Leitura de **JSON aninhado** e achatamento para tabela com `pd.json_normalize()`.
  * Construção de uma tabela-mestre (dimensão) pronta para análise no `pandas`.

### Parte 2 — APIs com Autenticação como Produto de Dados (Serper + Groq IA)
* **Contexto de negócio:** monitoramento de preços de produtos no Google Shopping, onde cada loja escreve o título de forma diferente (ex.: `"Café Pilão 500g"` vs. `"KIT 2 Café Pilão 500g"`).
* **Fluxo encadeado de duas APIs:**
  1. **API 1 — Serper (`POST https://google.serper.dev/shopping`):** coleta preços reais no Brasil usando autenticação por cabeçalho `X-API-KEY` e converte textos de preço (`"R$ 24,90"`) em valores numéricos.
  2. **API 2 — Groq IA (`POST https://api.groq.com/openai/v1/chat/completions`):** envia os títulos em lote autenticando via `Authorization: Bearer <token>` e força saída estruturada (`response_format: json_object`) para padronizar **marca, produto, variante, quantidade e peso em gramas**.
  3. **Análise no `pandas`:** cruza as duas tabelas, calcula o **`preco_por_kg`** e gera o ranking de ofertas e médias por marca.
  4. **Extra didático:** demonstração prática de erro **`401 Unauthorized`** ao enviar um token inválido.

---

## Parte 3 — Criando Nossas Próprias APIs com FastAPI

Nesta etapa, invertemos o papel: deixamos de ser apenas consumidores e passamos a **construir APIs em Python** e testá-las pelo **Swagger UI (`/docs`)** e pelo **notebook (`requests`)**.

### 3.1. API Simples (`exemplo_fastapi/`)
Projetada para os primeiros minutos de código ao vivo, sem Pydantic:
* **`exemplo_fastapi/main.py`:** esqueleto comentado por etapas para preencher em aula.
* **`exemplo_fastapi/gabarito.py`:** versão completa com 3 endpoints:
  * `GET /` — *Health check* (confirma que a API está no ar).
  * `GET /numeros` (ou `/calculos`) — gera lista de números aleatórios com parâmetro validado via `Query`.
  * `POST /media` — recebe uma lista de números no corpo JSON, valida lista vazia com `HTTPException(422)` e retorna a média.

### 3.2. API de Regressão Linear (`regressao_fastapi/main.py`)
Conecta o tema de APIs diretamente com **Regressão Linear** (Mínimos Quadrados Ordinários — OLS) em Python puro:
* **Contrato de dados com Pydantic (`BaseModel` + `Field`):** valida listas `x`, `y` (mínimo 2 pontos) e um valor opcional `x_novo`, gerando automaticamente a documentação e os exemplos no `/docs`.
* **Endpoints:**
  * `GET /` — *Health check* com título e versão da API.
  * `GET /v1/calculos` — gera dados sintéticos `(x, y)` com tendência linear e ruído configurável (`?quantidade=25&ruido=15`).
  * `POST /v1/regressao` — valida tamanho/variância com `HTTPException(422)`, ajusta `y = a*x + b`, calcula **$R^2$**, os valores previstos da reta (`y_predito`) e a previsão para `x_novo`.

---

## Parte 4 — Front-end Interativo em Streamlit (`app/streamlit_app.py`)

Painel web que consome a API de Regressão Linear via `requests`, demonstrando na prática a separação **Front-end ↔ Back-end**:
* Monitoramento de status do back-end em tempo real (`GET /`).
* Dois modos de entrada: **gerar amostra sintética via API** (sliders de quantidade e ruído) ou **digitar pontos manualmente** em tabela editável.
* 4 cards de métricas (`Equação`, `Inclinação β₁`, `R²` e `Previsão para X`).
* Gráfico interativo em **Altair** (pontos observados + reta ajustada + losango da previsão).
* Expander didático exibindo o **JSON bruto retornado pela API**.

---

## Cola de Comandos (Rodar Localmente a partir da Raiz)

```powershell
# Ativar ambiente virtual
.\venv\Scripts\Activate.ps1

# 1. API Simples (esqueleto para aula ao vivo)
uvicorn exemplo_fastapi.main:app --reload

# 2. API Simples (gabarito pronto)
uvicorn exemplo_fastapi.gabarito:app --reload

# 3. API de Regressão Linear (Terminal 1 — porta 8000)
uvicorn regressao_fastapi.main:app --reload

# 4. Painel Streamlit de Regressão (Terminal 2 — consome a porta 8000)
streamlit run app/streamlit_app.py

# (Opcional) Rodar uma 2ª API simultaneamente em outra porta
uvicorn exemplo_fastapi.gabarito:app --reload --port 8001
```

**Endereços locais úteis:**
* API (Health Check): `http://127.0.0.1:8000/`
* Documentação Swagger interativa: `http://127.0.0.1:8000/docs`
* Painel Streamlit: `http://localhost:8501`

---

## Parte 5 — Deploy na Nuvem (Vercel + Streamlit Community Cloud)

> Para o passo a passo detalhado com tabela de troubleshooting, consulte [GUIA_DEPLOY_VERCEL_STREAMLIT.md](GUIA_DEPLOY_VERCEL_STREAMLIT.md).

### Resumo do Deploy
1. **GitHub:** confirme que `.env` e `venv/` estão no `.gitignore` e faça `git push` para o repositório.
2. **Back-end na Vercel (`vercel.com`):**
   * **Add New → Project** → importe o repositório.
   * Defina **Root Directory** como **`regressao_fastapi`** (usa o `regressao_fastapi/requirements.txt` enxuto apenas com `fastapi`).
   * Faça o deploy e copie a URL gerada (ex.: `https://sua-api.vercel.app`).
   * Valide acessando `https://sua-api.vercel.app/docs`.
3. **Front-end no Streamlit Community Cloud (`share.streamlit.io`):**
   * **New app** → selecione o mesmo repositório e informe **Main file path:** `app/streamlit_app.py`.
   * Em **Advanced settings → Secrets**, configure a URL da API da Vercel:
     ```toml
     API_URL = "https://sua-api.vercel.app"
     ```
   * Clique em **Deploy**.

### Consumindo a API publicada direto do Google Colab
Com o back-end na Vercel, qualquer aluno pode consumir a API direto do Colab:

```python
import requests

BASE_URL = "https://sua-api.vercel.app"

amostra = requests.get(f"{BASE_URL}/v1/calculos", params={"quantidade": 20, "ruido": 10}).json()
res = requests.post(
    f"{BASE_URL}/v1/regressao",
    json={"x": amostra["x"], "y": amostra["y"], "x_novo": 60}
).json()

print(res["equacao"], "| R²:", res["r2"], "| Previsão:", res["previsao_y"])
```

---

## Materiais de Apoio neste Repositório
* [RAF.md](RAF.md) — Roteiro pedagógico completo da aula de FastAPI (endpoints, métodos HTTP, Pydantic `BaseModel`/`Field`, assincronismo e tipagem).
* [GUIA_DEPLOY_VERCEL_STREAMLIT.md](GUIA_DEPLOY_VERCEL_STREAMLIT.md) — Instruções detalhadas de deploy na Vercel e no Streamlit Cloud + solução de problemas comuns.
