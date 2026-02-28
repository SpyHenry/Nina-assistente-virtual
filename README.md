# Agente de IA — Nina (Planejadora Financeira)

Aplicação de chat com **LLM local via Ollama** para educação financeira e planejamento de metas.

O projeto agora possui duas interfaces:

- **Streamlit** (app rápida para uso local)
- **Site HTML** consumindo **API FastAPI**

A Nina ajuda o usuário a organizar orçamento, entender hábitos de gastos e planejar objetivos financeiros com linguagem simples.

## Objetivo do agente

- Ensinar organização financeira pessoal de forma didática
- Usar dados do cliente para exemplos personalizados
- Não recomendar investimentos específicos
- Responder apenas dentro do escopo de planejamento financeiro pessoal

## Tecnologias

- Python 3.10+
- Streamlit
- FastAPI
- Uvicorn
- Pandas
- Requests
- Ollama (local)

## Estrutura do projeto

```text
Agente de IA/
├── data/
│   ├── historico_atendimento.csv
│   ├── perfil_investidor.json
│   ├── produtos_financeiros.json
│   └── transacoes.csv
├── docs/
│   ├── 01-documentacao-agente.md
│   ├── 02-base-conhecimento.md
│   └── 03-prompts.md
├── web/
│   └── index.html
└── src/
    ├── app.py
    ├── api.py
    └── nina_service.py
```

## Pré-requisitos

1. Ter o **Python** instalado
2. Ter o **Ollama** instalado e em execução
3. Baixar ao menos um dos modelos usados no app:
   - `gemma3:1b`
   - `gemma3`

## Instalação

No diretório raiz do projeto:

```bash
pip install -r requirements.txt
```

## Configuração do Ollama

Inicie o serviço do Ollama e baixe os modelos (uma vez):

```bash
ollama pull gemma3:1b
ollama pull gemma3
```

O app usa o endpoint local:

- `http://localhost:11434/api/generate`

## Como executar (Streamlit)

No diretório raiz do projeto:

```bash
streamlit run src/app.py
```

Abra o navegador no endereço exibido pelo Streamlit (normalmente `http://localhost:8501`).

## Como executar (Site + API)

### 1) Subir a API

No diretório raiz do projeto:

```bash
uvicorn src.api:app --reload
```

API disponível em `http://localhost:8000`.

### 2) Subir o front-end estático

Em outro terminal, no diretório raiz:

```bash
python -m http.server 5500
```

Depois abra:

- `http://localhost:5500/web/index.html`

## Como funciona

1. `src/nina_service.py` carrega os dados em `data/` e monta o contexto
2. O mesmo serviço é usado por:
    - `src/app.py` (interface Streamlit)
    - `src/api.py` (endpoint HTTP para websites)
3. A pergunta é enviada ao Ollama com fallback de modelos
4. A resposta é renderizada na interface escolhida

## Comportamento e limites da Nina

- Foco em educação financeira e planejamento de metas
- Linguagem simples e acolhedora
- Não faz recomendação de investimento específico
- Não responde temas fora do escopo
- Admite quando não possui informação suficiente

## Troubleshooting

- **Erro de conexão com Ollama**: confirme se o serviço está ativo na porta `11434`
- **Modelo não encontrado**: execute `ollama pull gemma3:1b` e/ou `ollama pull gemma3`
- **Arquivo de dados ausente**: valide se todos os arquivos em `data/` existem
- **Erro ao abrir o site com arquivo local (`file://`)**: sirva a pasta com `python -m http.server 5500`
- **Erro de API no site**: confirme se `uvicorn src.api:app --reload` está rodando na porta `8000`

## Endpoints da API

- `GET /health` → status da API
- `POST /chat` → envia `{ "mensagem": "..." }` e retorna `{ "resposta": "..." }`
