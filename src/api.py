from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

try:
    from src.nina_service import aquecer_modelo, carregar_contexto, perguntar
except ModuleNotFoundError:
    from nina_service import aquecer_modelo, carregar_contexto, perguntar


class ChatRequest(BaseModel):
    mensagem: str


class ChatResponse(BaseModel):
    resposta: str


app = FastAPI(title="Nina API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_contexto = carregar_contexto()


@app.on_event("startup")
def startup() -> None:
    aquecer_modelo()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest) -> ChatResponse:
    resposta = perguntar(payload.mensagem, _contexto)
    return ChatResponse(resposta=resposta)