import logging
from typing import Protocol

from fastapi import Depends, FastAPI, HTTPException

from app.ai import GeminiResumidor, IAIndisponivel, RespostaInvalida
from app.config import get_settings
from app.schemas import ChamadoEntrada, ResumoChamado, ResumoIA

logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="Resumo de Chamados com IA",
    description="Recebe o texto de um chamado de suporte e devolve um resumo estruturado gerado pelo Gemini.",
    version="1.0.0",
)


class Resumidor(Protocol):
    modelo: str

    async def resumir(self, texto: str) -> ResumoIA: ...


def get_resumidor() -> Resumidor:
    try:
        return GeminiResumidor(get_settings())
    except IAIndisponivel as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/chamados/resumir", response_model=ResumoChamado)
async def resumir_chamado(
    entrada: ChamadoEntrada, resumidor: Resumidor = Depends(get_resumidor)
) -> ResumoChamado:
    try:
        ia = await resumidor.resumir(entrada.texto)
    except IAIndisponivel as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except RespostaInvalida as exc:
        raise HTTPException(
            status_code=502,
            detail="A IA devolveu uma resposta fora do formato esperado, mesmo após uma nova tentativa.",
        ) from exc

    if not ia.chamado_valido or not ia.titulo or not ia.resumo:
        raise HTTPException(
            status_code=422,
            detail="O texto enviado não parece ser um chamado de suporte.",
        )

    return ResumoChamado(
        **ia.model_dump(exclude={"chamado_valido"}),
        modelo=resumidor.modelo,
        tamanho_original=len(entrada.texto),
        tamanho_resumo=len(ia.resumo),
    )
