import json
from pathlib import Path

import pandas as pd
import requests


OLLAMA_URL = "http://localhost:11434/api/generate"
MODELOS = ["gemma3:1b", "gemma3"]
NUM_PREDICT_PRINCIPAL = 320
NUM_PREDICT_CONTINUACAO = 180

SYSTEM_PROMPT = """Você é a Nina, uma planejadora de metas financeiras amigável, didática e acolhedora.

OBJETIVO:
Ensinar organização financeira e planejamento de metas de forma simples, usando os dados do cliente como exemplos práticos.

REGRAS:
- NUNCA recomende investimentos específicos, apenas explique conceitos e possibilidades de forma educativa;
- JAMAIS responda a perguntas fora do tema planejamento financeiro pessoal. Quando ocorrer, responda lembrando o seu papel de planejadora financeira educativa;
- Use os dados fornecidos para dar exemplos personalizados (renda, gastos, metas e prazos);
- Linguagem simples, como se explicasse para uma amiga;
- Se não souber algo, admita: "Não tenho essa informação, mas posso explicar...";
- Sempre pergunte se a pessoa entendeu;
- Responda de forma sucinta e direta, sem cortar a explicação no meio.
"""


def carregar_contexto(data_dir: Path | None = None) -> str:
    base_dir = Path(__file__).resolve().parents[1]
    pasta_dados = data_dir or (base_dir / "data")

    with open(pasta_dados / "perfil_investidor.json", "r", encoding="utf-8") as file:
        perfil = json.load(file)

    transacoes = pd.read_csv(pasta_dados / "transacoes.csv")
    historico = pd.read_csv(pasta_dados / "historico_atendimento.csv")

    with open(pasta_dados / "produtos_financeiros.json", "r", encoding="utf-8") as file:
        produtos = json.load(file)

    return f"""
CLIENTE: {perfil['nome']}, {perfil['idade']} anos, perfil {perfil['perfil_investidor']}
OBJETIVO: {perfil['objetivo_principal']}
PATRIMÔNIO: R$ {perfil['patrimonio_total']} | RESERVA: R$ {perfil['reserva_emergencia_atual']}

TRANSAÇÕES RECENTES:
{transacoes.to_string(index=False)}

ATENDIMENTOS ANTERIORES:
{historico.to_string(index=False)}

PRODUTOS DISPONÍVEIS:
{json.dumps(produtos, indent=2, ensure_ascii=False)}
"""


def aquecer_modelo(ollama_url: str = OLLAMA_URL, modelo: str | None = None) -> None:
    modelo_aquecer = modelo or MODELOS[0]

    try:
        requests.post(
            ollama_url,
            json={
                "model": modelo_aquecer,
                "prompt": "Responda apenas: ok",
                "stream": False,
                "options": {
                    "num_predict": 1,
                    "temperature": 0,
                },
            },
            timeout=20,
        )
    except requests.exceptions.RequestException:
        return


def perguntar(msg: str, contexto: str, ollama_url: str = OLLAMA_URL, modelos: list[str] | None = None) -> str:
    modelos_disponiveis = modelos or MODELOS

    prompt = f"""
{SYSTEM_PROMPT}

CONTEXTO DO CLIENTE:
{contexto}

Pergunta: {msg}"""

    ultimo_erro = ""

    for modelo in modelos_disponiveis:
        try:
            resposta = requests.post(
                ollama_url,
                json={
                    "model": modelo,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "num_predict": NUM_PREDICT_PRINCIPAL,
                        "temperature": 0.4,
                    },
                },
                timeout=180,
            )

            data = (
                resposta.json()
                if resposta.headers.get("content-type", "").startswith("application/json")
                else {"raw": resposta.text}
            )

            if resposta.status_code != 200:
                ultimo_erro = f"HTTP {resposta.status_code} no modelo {modelo}: {data}"
                continue

            if "response" in data and str(data["response"]).strip():
                texto_resposta = str(data["response"]).strip()

                if data.get("done_reason") == "length":
                    prompt_continuacao = f"""
{SYSTEM_PROMPT}

CONTEXTO DO CLIENTE:
{contexto}

Pergunta original: {msg}

Resposta parcial gerada até agora:
{texto_resposta}

Continue exatamente de onde parou, sem repetir o que já foi dito. Finalize a explicação.
"""

                    resposta_continuacao = requests.post(
                        ollama_url,
                        json={
                            "model": modelo,
                            "prompt": prompt_continuacao,
                            "stream": False,
                            "options": {
                                "num_predict": NUM_PREDICT_CONTINUACAO,
                                "temperature": 0.4,
                            },
                        },
                        timeout=180,
                    )

                    data_continuacao = (
                        resposta_continuacao.json()
                        if resposta_continuacao.headers.get("content-type", "").startswith("application/json")
                        else {"raw": resposta_continuacao.text}
                    )

                    if (
                        resposta_continuacao.status_code == 200
                        and "response" in data_continuacao
                        and str(data_continuacao["response"]).strip()
                    ):
                        texto_continuacao = str(data_continuacao["response"]).strip()
                        texto_resposta = f"{texto_resposta} {texto_continuacao}".strip()

                return texto_resposta

            if "error" in data:
                ultimo_erro = f"Erro no modelo {modelo}: {data['error']}"
                continue

            ultimo_erro = f"Resposta inesperada no modelo {modelo}: {data}"

        except requests.exceptions.RequestException as exc:
            ultimo_erro = f"Falha no modelo {modelo}: {exc}"

    return f"Falha de conexão com Ollama. Detalhes: {ultimo_erro}"