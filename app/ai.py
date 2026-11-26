"""Integração com o Google Gemini: timeout, novas tentativas, modelo reserva e validação."""

import asyncio
import logging

from pydantic import ValidationError

from app.config import Settings, load_system_prompt
from app.schemas import ResumoIA

logger = logging.getLogger(__name__)

# Códigos que indicam instabilidade temporária do Google (vale tentar de novo).
CODIGOS_TEMPORARIOS = {429, 500, 503, 504}


class IAIndisponivel(Exception):
    """A IA não respondeu (chave ausente, rede, cota, sobrecarga)."""


class RespostaInvalida(Exception):
    """A IA respondeu, mas fora do formato esperado, mesmo após nova tentativa."""


class GeminiResumidor:
    def __init__(self, settings: Settings):
        if not settings.gemini_api_key:
            raise IAIndisponivel("GEMINI_API_KEY não configurada no .env")
        from google import genai

        self._client = genai.Client(api_key=settings.gemini_api_key)
        self._settings = settings
        self._modelos = [settings.gemini_model]
        if settings.gemini_fallback_model and settings.gemini_fallback_model != settings.gemini_model:
            self._modelos.append(settings.gemini_fallback_model)
        self.modelo = settings.gemini_model  # atualizado com o modelo que efetivamente respondeu

    async def _chamar_modelo(self, modelo: str, texto: str) -> str:
        from google.genai import types

        config = types.GenerateContentConfig(
            system_instruction=load_system_prompt(),
            temperature=self._settings.gemini_temperature,
            response_mime_type="application/json",
            response_schema=ResumoIA,
        )
        resp = await asyncio.wait_for(
            self._client.aio.models.generate_content(
                model=modelo,
                contents=f"Chamado:\n\"\"\"\n{texto}\n\"\"\"",
                config=config,
            ),
            timeout=self._settings.gemini_timeout,
        )
        return resp.text or ""

    async def _chamar(self, texto: str) -> str:
        """Tenta cada modelo; em erro temporário, espera um pouco e tenta de novo."""
        from google.genai import errors

        ultimo_motivo = "erro desconhecido"
        for modelo in self._modelos:
            for tentativa, espera in enumerate((0, 3), start=1):
                if espera:
                    await asyncio.sleep(espera)
                try:
                    bruto = await self._chamar_modelo(modelo, texto)
                    self.modelo = modelo
                    return bruto
                except asyncio.TimeoutError:
                    ultimo_motivo = f"o modelo {modelo} não respondeu em {self._settings.gemini_timeout:.0f}s"
                except errors.APIError as exc:
                    if exc.code == 404:
                        # modelo inexistente ou descontinuado: passa para o próximo modelo
                        ultimo_motivo = f"o modelo {modelo} não está disponível para esta chave (404)"
                        logger.warning(ultimo_motivo)
                        break
                    if exc.code not in CODIGOS_TEMPORARIOS:
                        # chave inválida, modelo inexistente etc.: não adianta repetir
                        logger.error("Erro definitivo do Gemini (%s): %s", exc.code, exc)
                        raise IAIndisponivel(f"o Gemini recusou a requisição (código {exc.code}); confira a chave e o modelo no .env") from exc
                    ultimo_motivo = f"o modelo {modelo} está sobrecarregado ou com limite de uso (código {exc.code})"
                except Exception as exc:  # rede, DNS etc.
                    ultimo_motivo = f"falha de conexão com o Gemini ({type(exc).__name__})"
                logger.warning("Tentativa %s com %s falhou: %s", tentativa, modelo, ultimo_motivo)
        raise IAIndisponivel(f"IA temporariamente indisponível: {ultimo_motivo}. Tente novamente em instantes.")

    async def resumir(self, texto: str) -> ResumoIA:
        ultimo_erro: Exception | None = None
        for tentativa in (1, 2):
            bruto = await self._chamar(texto)
            try:
                return ResumoIA.model_validate_json(bruto)
            except ValidationError as exc:
                logger.warning("Resposta fora do formato na tentativa %s: %s", tentativa, bruto[:300])
                ultimo_erro = exc
        raise RespostaInvalida(str(ultimo_erro))
