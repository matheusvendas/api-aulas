# =============================================================================
# ETAPA 1 — IMPORTAÇÕES
# =============================================================================
# - FastAPI: cria a API e os endpoints (rotas)
# - Query: valida parâmetros enviados na URL (ex.: /numeros?quantidade=5)
# - HTTPException: devolve um erro HTTP claro quando uma regra falha
import random
from fastapi import FastAPI

# =============================================================================
# ETAPA 2 — CRIAÇÃO DA APLICAÇÃO (O OBJETO `app`)
# =============================================================================
# Para colocar esta API no ar (rodando na pasta raiz do projeto):
#   uvicorn exemplo_fastapi.main:app --reload
# Depois abra no navegador: http://127.0.0.1:8000/docs




# =============================================================================
# ETAPA 3 — ENDPOINT 1: HEALTH CHECK (GET /)
# =============================================================================
# Rota raiz usada apenas para confirmar que a API está ligada e respondendo.




# =============================================================================
# ETAPA 4 — ENDPOINT 2: GERAR NÚMEROS ALEATÓRIOS (GET /numeros)
# =============================================================================
# Usa GET porque estamos apenas pedindo dados ao servidor.
# Exemplo na URL: http://127.0.0.1:8000/numeros?quantidade=5





# =============================================================================
# ETAPA 5 — ENDPOINT 3: CALCULAR MÉDIA (POST /media)
# =============================================================================
# Usa POST porque o cliente envia a lista de números no corpo (body) da requisição,
# ex.: [10, 20, 30, 40]

