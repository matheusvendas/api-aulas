# Guia Completo de Deploy — FastAPI (Vercel) + Streamlit (Streamlit Cloud)

Este guia mostra passo a passo como colocar no ar:
1. **Back-end (API FastAPI):** hospedado na **Vercel** (`regressao_fastapi/main.py`)
2. **Front-end (Painel visual):** hospedado no **Streamlit Community Cloud** (`app/streamlit_app.py`)

```text
                        ┌───────────────────────────────┐
                        │     GitHub (Repositório)      │
                        └───────┬───────────────┬───────┘
                                │               │
                  Deploy auto   ▼               ▼   Deploy auto
                  ┌──────────────────┐     ┌─────────────────────────┐
                  │  Vercel (API)    │     │  Streamlit Cloud (UI)   │
                  │  FastAPI         │◀────│  app/streamlit_app.py   │
                  │  /v1/calculos    │HTTPS│  (lê API_URL de Secrets)│
                  │  /v1/regressao   │     └─────────────────────────┘
                  └──────────────────┘
                           ▲
                           │ HTTPS (requests)
                  ┌──────────────────┐
                  │  Alunos no Colab │
                  └──────────────────┘
```

---

## Pré-requisitos

* Conta no **GitHub** (`github.com`)
* Conta gratuita na **Vercel** (`vercel.com`) — pode entrar com o próprio GitHub
* Conta gratuita no **Streamlit Community Cloud** (`share.streamlit.io`) — pode entrar com o próprio GitHub

### Estrutura de arquivos já preparada no projeto

```text
Webscraping/
├── .gitignore                        # Garante que .env e venv/ NÃO subam no GitHub
├── requirements.txt                  # Dependências usadas pelo Streamlit Cloud
├── regressao_fastapi/
│   ├── main.py                       # API FastAPI (objeto `app`)
│   └── requirements.txt              # Apenas `fastapi` (deploy enxuto na Vercel)
└── app/
    └── streamlit_app.py              # Front-end que lê `API_URL` via st.secrets
```

---

## Passo 1 — Subir o projeto para o GitHub

Antes de fazer `push`, confirme que o arquivo `.gitignore` contém pelo menos:

```text
.env
venv/
.venv/
__pycache__/
```

No terminal, na pasta raiz do projeto:

```powershell
git init
git status
```

> **Conferência obrigatória:** verifique na saída do `git status` se `.env` e `venv/` **não** aparecem listados.

Se estiver tudo certo, envie para o seu repositório no GitHub:

```powershell
git add .
git commit -m "Prepara FastAPI para Vercel e Streamlit para Cloud"
git branch -M main
git remote add origin https://github.com/SEU_USUARIO/SEU_REPOSITORIO.git
git push -u origin main
```

---

## Passo 2 — Deploy do Back-end (FastAPI) na Vercel

1. Acesse [vercel.com](https://vercel.com) e faça login com sua conta do GitHub.
2. No painel principal, clique em **Add New… → Project**.
3. Encontre o repositório do projeto e clique em **Import**.
4. Na tela de configuração do projeto:
   * **Project Name:** escolha um nome simples (ex.: `api-regressao-dados`).
   * **Root Directory:** clique em **Edit**, selecione a pasta **`regressao_fastapi`** e clique em **Continue**.
     > **Por que isso é essencial?** Assim a Vercel instala apenas o `regressao_fastapi/requirements.txt` (leve, só `fastapi`) e encontra direto o `main.py` com `app = FastAPI(...)`.
   * **Framework Preset:** deixe como `Other` (ou `FastAPI`, se a Vercel detectar automaticamente).
5. Clique em **Deploy** e aguarde cerca de 30 a 60 segundos.

### Testando o Back-end no ar
Ao concluir, a Vercel vai gerar uma URL pública, por exemplo:
`https://api-regressao-dados.vercel.app`

Teste no navegador:
* **Health Check:** `https://SUA-URL.vercel.app/` → deve retornar `{"status": "ok", ...}`
* **Documentação interativa (Swagger):** `https://SUA-URL.vercel.app/docs`
* **Geração de dados:** `https://SUA-URL.vercel.app/v1/calculos?quantidade=5`

> **Guarde essa URL** (sem barra `/` no final) para usar no Passo 3!

---

## Passo 3 — Deploy do Front-end no Streamlit Community Cloud

1. Acesse [share.streamlit.io](https://share.streamlit.io) e faça login com sua conta do GitHub.
2. Clique em **Create app** (ou **New app**) → escolha **Deploy a public app from GitHub**.
3. Preencha os campos:
   * **Repository:** `SEU_USUARIO/SEU_REPOSITORIO`
   * **Branch:** `main`
   * **Main file path:** `app/streamlit_app.py`
4. Clique em **Advanced settings…** (antes de clicar em Deploy):
   * Na caixa **Secrets**, cole a URL da sua API da Vercel no formato TOML:
     ```toml
     API_URL = "https://api-regressao-dados.vercel.app"
     ```
   * Clique em **Save**.
5. Clique em **Deploy!** e aguarde a instalação das dependências (~1 a 2 minutos).

### Testando o Front-end no ar
Quando o painel abrir:
* Confira na barra lateral esquerda se aparece **🟢 Online — API de Regressão Linear (v1.0.0)** apontando para a URL da Vercel.
* Teste mexer nos sliders de **Quantidade de pontos**, **Nível de ruído** e **Novo valor de X** para ver o gráfico e as métricas atualizando em tempo real.
* Abra o expander **🔍 Ver JSON bruto retornado pela API** para conferir a resposta real vinda da Vercel.

*(Se precisar alterar a URL da API depois do deploy, basta ir no painel do Streamlit Cloud → menu `⋮` do app → **Settings → Secrets** e salvar novamente.)*

---

## Passo 4 — Como os alunos consomem a API direto do Google Colab

Com a API publicada na Vercel, os alunos não precisam instalar FastAPI nem Uvicorn — basta usar `requests` no Colab:

```python
import requests

BASE_URL = "https://SUA-URL.vercel.app"

# 1. Gerar amostra (GET)
amostra = requests.get(f"{BASE_URL}/v1/calculos", params={"quantidade": 15, "ruido": 10}).json()

# 2. Ajustar regressão e prever para X = 60 (POST)
resultado = requests.post(
    f"{BASE_URL}/v1/regressao",
    json={"x": amostra["x"], "y": amostra["y"], "x_novo": 60}
).json()

print("Equação:", resultado["equacao"])
print("R²:", resultado["r2"])
print("Previsão para X=60:", resultado["previsao_y"])
```

---

## Atualizações futuras (CI/CD automático)

Sempre que você editar o código localmente e fizer `git push`:
* Alterações em `regressao_fastapi/` disparam um novo deploy automático na **Vercel**.
* Alterações em `app/streamlit_app.py` atualizam automaticamente o app no **Streamlit Cloud**.

---

## Solução Rápida de Problemas (Troubleshooting)

| Sintoma | Causa provável | Como resolver |
| :--- | :--- | :--- |
| **`404 NOT_FOUND` na Vercel** | *Root Directory* ficou na raiz em vez de `regressao_fastapi`. | Na Vercel: **Settings → General → Root Directory** → defina `regressao_fastapi` e faça **Redeploy**. |
| **Deploy da Vercel falha por tamanho (> 250 MB)** | Vercel leu o `requirements.txt` da raiz (com `pandas`, `matplotlib`, etc.). | Confirme que **Root Directory** está apontando para `regressao_fastapi` (que só tem `fastapi`). |
| **Streamlit mostra `API offline em http://127.0.0.1:8000`** | A chave `API_URL` não foi configurada em **Secrets** no Streamlit Cloud. | No Streamlit Cloud: **Settings → Secrets** → adicione `API_URL = "https://..."` e reinicie o app. |
| **Primeira requisição demora ~2s** | *Cold start* normal de função serverless na Vercel. | Comportamento esperado; as chamadas seguintes respondem em milissegundos. |
| **Erro de import no Streamlit Cloud** | Pacote faltando no `requirements.txt` da raiz. | Confirme que `streamlit`, `requests` e `pandas` estão listados no `requirements.txt` da raiz e faça `git push`. |
