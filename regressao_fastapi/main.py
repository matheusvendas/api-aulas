# =============================================================================
# ETAPA 1 — IMPORTAÇÕES
# =============================================================================
# - FastAPI: framework principal para criar a API e registrar rotas (endpoints)
# - HTTPException: permite devolver erros HTTP padronizados (ex.: 422, 400, 404)
# - Query: valida parâmetros enviados na URL (ex.: ?quantidade=20&ruido=15)
# - BaseModel / Field (Pydantic): define e valida o formato do JSON recebido no POST
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
import random


# =============================================================================
# ETAPA 2 — CRIAÇÃO E CONFIGURAÇÃO DA APLICAÇÃO (O OBJETO `app`)
# =============================================================================
# É esse objeto `app` que o servidor Uvicorn procura quando rodamos:
#   uvicorn app.main:app --reload
# Os metadados abaixo (title, description, version) aparecem automaticamente no /docs.
app = FastAPI(
    title="API de Regressão Linear",
    description="API didática para a turma de Introdução à Ciência de Dados (FastAPI + Regressão Linear)",
    version="1.0.0",
)


# =============================================================================
# ETAPA 3 — CONTRATO DE DADOS DE ENTRADA (SCHEMA PYDANTIC)
# =============================================================================
# Antes de criar o endpoint POST, definimos o "contrato" do JSON que o cliente precisa enviar.
# O Pydantic valida automaticamente os tipos (ex.: list[float]) e regras (min_length=2).
# Se o cliente mandar dados inválidos, o FastAPI barra antes da função rodar e retorna erro 422.
class DadosRegressao(BaseModel):
    x: list[float] = Field(
        ...,  # `...` indica que o campo é obrigatório
        min_length=2,
        description="Valores da variável explicativa (X), ex.: investimento em marketing (R$ mil)",
        examples=[[10, 20, 30, 40, 50]],
    )
    y: list[float] = Field(
        ...,
        min_length=2,
        description="Valores da variável alvo (Y), ex.: vendas realizadas (R$ mil)",
        examples=[[28, 52, 69, 91, 114]],
    )
    x_novo: float | None = Field(
        default=None,  # Campo opcional: se não for enviado, assume None
        description="Valor opcional de X para realizar uma previsão com a reta ajustada",
        examples=[60],
    )


# =============================================================================
# ETAPA 4 — ENDPOINT 1: HEALTH CHECK (GET /)
# =============================================================================
# Decorador @app.get("/") associa a URL raiz ao método HTTP GET (apenas leitura/consulta).
# Todo dicionário Python retornado pela função é convertido automaticamente para JSON.
@app.get("/", tags=["Sistema"], summary="Health Check")
def health_check():
    """Health check — confirma que a API está no ar."""
    return {"status": "ok", "service": app.title, "version": app.version}


# =============================================================================
# ETAPA 5 — ENDPOINT 2: GET COM QUERY PARAMETERS (/v1/calculos)
# =============================================================================
# Usa GET porque o cliente só está pedindo dados ao servidor.
# Os parâmetros vêm na própria URL, ex.: /v1/calculos?quantidade=25&ruido=10
# O `Query(...)` aplica validação automática de tipo e intervalo (ge = mínimo, le = máximo).
@app.get("/v1/calculos", tags=["Regressão Linear"], summary="Gerar dados sintéticos (X, Y)")
def gerar_dados_regressao(
    quantidade: int = Query(
        default=20,
        ge=3,
        le=100,
        description="Quantidade de pontos (X, Y) a gerar (entre 3 e 100)",
    ),
    ruido: float = Query(
        default=15.0,
        ge=0.0,
        le=100.0,
        description="Intensidade do ruído aleatório adicionado a Y",
    ),
):
    """Gera uma amostra sintética com tendência linear (ex.: Investimento vs. Vendas)."""
    x = [round(random.uniform(5, 80), 2) for _ in range(quantidade)]
    # Relação real simulada: y ≈ 2.2 * x + 15 + ruído
    y = [round(2.2 * xi + 15 + random.uniform(-ruido, ruido), 2) for xi in x]
    return {"quantidade": quantidade, "ruido": ruido, "x": x, "y": y}


# =============================================================================
# ETAPA 6 — ENDPOINT 3: POST RECEBENDO JSON NO CORPO (/v1/regressao)
# =============================================================================
# Usa POST porque o cliente precisa enviar dados estruturados (listas X e Y) no corpo (body)
# da requisição para o servidor processar. O parâmetro `entrada: DadosRegressao` aciona
# automaticamente a validação do Pydantic definida na Etapa 3.
@app.post("/v1/regressao", tags=["Regressão Linear"], summary="Ajustar Regressão Linear e prever")
def calcular_regressao_linear(entrada: DadosRegressao):
    """Ajusta uma regressão linear simples (y = a*x + b), calcula R² e prevê para x_novo."""
    x, y = entrada.x, entrada.y

    # --- 6.1. Validação de regras de negócio (retorna erro HTTP 422 se falhar) ---
    if len(x) != len(y):
        raise HTTPException(
            status_code=422,
            detail="As listas 'x' e 'y' precisam ter exatamente a mesma quantidade de elementos.",
        )

    # --- 6.2. Processamento / Lógica de Ciência de Dados (Regressão Linear - OLS) ---
    n = len(x)
    media_x = sum(x) / n
    media_y = sum(y) / n

    # Cálculo dos coeficientes pelo Método dos Mínimos Quadrados Ordinários (OLS)
    numerador = sum((xi - media_x) * (yi - media_y) for xi, yi in zip(x, y))
    denominador = sum((xi - media_x) ** 2 for xi in x)

    if denominador == 0:
        raise HTTPException(
            status_code=422,
            detail="Os valores de 'x' não podem ser todos iguais (variância zero).",
        )

    inclinacao = numerador / denominador
    intercepto = media_y - inclinacao * media_x

    # Valores previstos pela reta e Coeficiente de Determinação (R²)
    y_predito = [round(inclinacao * xi + intercepto, 2) for xi in x]
    ss_res = sum((yi - y_hat) ** 2 for yi, y_hat in zip(y, y_predito))
    ss_tot = sum((yi - media_y) ** 2 for yi in y)
    r2 = 1 - (ss_res / ss_tot) if ss_tot != 0 else 1.0

    # Previsão para um novo valor de X (caso o cliente tenha enviado `x_novo`)
    previsao = (
        round(inclinacao * entrada.x_novo + intercepto, 2)
        if entrada.x_novo is not None
        else None
    )

    sinal = "+" if intercepto >= 0 else "-"
    equacao = f"y = {inclinacao:.2f}x {sinal} {abs(intercepto):.2f}"

    # --- 6.3. Retorno da resposta (dicionário convertido em JSON para o cliente) ---
    return {
        "n_observacoes": n,
        "inclinacao": round(inclinacao, 4),
        "intercepto": round(intercepto, 4),
        "equacao": equacao,
        "r2": round(r2, 4),
        "x_novo": entrada.x_novo,
        "previsao_y": previsao,
        "y_predito": y_predito,
    }
