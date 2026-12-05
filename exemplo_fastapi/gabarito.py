# =============================================================================
# ETAPA 1 — IMPORTAÇÕES
# =============================================================================
# - FastAPI: cria a API e os endpoints (rotas)
# - Query: valida parâmetros enviados na URL (ex.: /numeros?quantidade=5)
# - HTTPException: devolve um erro HTTP claro quando uma regra falha
from fastapi import FastAPI, HTTPException, Query
import random


# =============================================================================
# ETAPA 2 — CRIAÇÃO DA APLICAÇÃO (O OBJETO `app`)
# =============================================================================
# Para colocar esta API no ar (rodando na pasta raiz do projeto):
#   uvicorn api_simples:app --reload
# Depois abra no navegador: http://127.0.0.1:8000/docs
app = FastAPI(
    title="Minha Primeira API Simples",
    description="Exemplo introdutório com geração de números aleatórios e cálculo de média",
    version="1.0.0",
)


# =============================================================================
# ETAPA 3 — ENDPOINT 1: HEALTH CHECK (GET /)
# =============================================================================
# Rota raiz usada apenas para confirmar que a API está ligada e respondendo.
@app.get("/", tags=["Sistema"], summary="Health Check")
def health_check():
    """Confirma que a API está no ar."""
    return {"status": "ok", "service": app.title, "version": app.version}


# =============================================================================
# ETAPA 4 — ENDPOINT 2: GERAR NÚMEROS ALEATÓRIOS (GET /numeros)
# =============================================================================
# Usa GET porque estamos apenas pedindo dados ao servidor.
# Exemplo na URL: http://127.0.0.1:8000/numeros?quantidade=5
@app.get("/numeros", tags=["Cálculos"], summary="Gerar lista de números aleatórios")
def gerar_numeros(
    quantidade: int = Query(
        default=5,
        ge=1,
        le=50,
        description="Quantos números aleatórios gerar (entre 1 e 50)",
    )
):
    """Retorna uma lista de números aleatórios entre 0 e 100."""
    numeros = [random.randint(0, 100) for _ in range(quantidade)]
    return {"quantidade": quantidade, "numeros": numeros}


# =============================================================================
# ETAPA 5 — ENDPOINT 3: CALCULAR MÉDIA (POST /media)
# =============================================================================
# Usa POST porque o cliente envia a lista de números no corpo (body) da requisição,
# ex.: [10, 20, 30, 40]
@app.post("/media", tags=["Cálculos"], summary="Calcular a média de uma lista")
def calcular_media(numeros: list[float]):
    """Recebe uma lista de números e retorna a média aritmética."""
    # Validação simples para evitar divisão por zero (retorna erro 422 em vez de crash 500)
    if len(numeros) == 0:
        raise HTTPException(
            status_code=422,
            detail="A lista de números não pode estar vazia.",
        )

    media = sum(numeros) / len(numeros)
    return {
        "quantidade": len(numeros),
        "media": round(media, 2),
    }
