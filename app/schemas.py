from typing import Literal

from pydantic import BaseModel, Field, field_validator

Categoria = Literal["acesso", "financeiro", "tecnico", "duvida", "sugestao", "outro"]
Prioridade = Literal["alta", "media", "baixa"]
Sentimento = Literal["positivo", "neutro", "negativo"]


class ChamadoEntrada(BaseModel):
    texto: str = Field(..., min_length=10, max_length=10_000, description="Texto do chamado")

    @field_validator("texto")
    @classmethod
    def nao_vazio(cls, v: str) -> str:
        v = v.strip()
        if len(v) < 10:
            raise ValueError("o texto do chamado precisa ter pelo menos 10 caracteres")
        return v


class ResumoIA(BaseModel):
    """Formato exato que a IA deve devolver (também enviado ao Gemini como schema)."""

    chamado_valido: bool
    titulo: str | None
    resumo: str | None
    categoria: Categoria
    prioridade: Prioridade
    sentimento_cliente: Sentimento
    problema_principal: str | None
    passos_ja_tentados: list[str]
    informacoes_faltantes: list[str]
    proxima_acao_sugerida: str | None
    justificativa_prioridade: str | None


class ResumoChamado(BaseModel):
    """Resposta da API: o resumo validado + metadados úteis para o n8n."""

    titulo: str
    resumo: str
    categoria: Categoria
    prioridade: Prioridade
    sentimento_cliente: Sentimento
    problema_principal: str | None
    passos_ja_tentados: list[str]
    informacoes_faltantes: list[str]
    proxima_acao_sugerida: str | None
    justificativa_prioridade: str | None
    modelo: str
    tamanho_original: int
    tamanho_resumo: int
