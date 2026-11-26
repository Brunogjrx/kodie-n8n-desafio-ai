"""Testes sem chamar a IA de verdade: o resumidor é substituído por um falso."""

from fastapi.testclient import TestClient

from app.ai import RespostaInvalida
from app.main import app, get_resumidor
from app.schemas import ResumoIA

RESUMO_OK = ResumoIA(
    chamado_valido=True,
    titulo="Erro ao emitir boleto",
    resumo="O cliente não consegue emitir o boleto do mês.",
    categoria="financeiro",
    prioridade="media",
    sentimento_cliente="negativo",
    problema_principal="Falha na emissão do boleto.",
    passos_ja_tentados=[],
    informacoes_faltantes=["Número do contrato"],
    proxima_acao_sugerida="Gerar a segunda via manualmente.",
    justificativa_prioridade="Um usuário afetado, com contorno.",
)


class Falso:
    modelo = "falso"

    def __init__(self, resultado):
        self.resultado = resultado

    async def resumir(self, texto):
        if isinstance(self.resultado, Exception):
            raise self.resultado
        return self.resultado


def cliente(resultado) -> TestClient:
    app.dependency_overrides[get_resumidor] = lambda: Falso(resultado)
    return TestClient(app)


def test_health():
    assert TestClient(app).get("/health").json() == {"status": "ok"}


def test_resumo_ok():
    r = cliente(RESUMO_OK).post("/chamados/resumir", json={"texto": "Não consigo emitir o boleto deste mês."})
    assert r.status_code == 200
    corpo = r.json()
    assert corpo["prioridade"] == "media"
    assert corpo["modelo"] == "falso"
    assert "chamado_valido" not in corpo


def test_texto_vazio_retorna_422():
    r = cliente(RESUMO_OK).post("/chamados/resumir", json={"texto": "   "})
    assert r.status_code == 422


def test_texto_sem_sentido_retorna_422():
    invalido = RESUMO_OK.model_copy(update={"chamado_valido": False, "titulo": None, "resumo": None})
    r = cliente(invalido).post("/chamados/resumir", json={"texto": "asdkjh qwe zxc 123 lorem"})
    assert r.status_code == 422
    assert "não parece ser um chamado" in r.json()["detail"]


def test_resposta_invalida_da_ia_retorna_502():
    r = cliente(RespostaInvalida("x")).post("/chamados/resumir", json={"texto": "O sistema caiu de novo hoje."})
    assert r.status_code == 502
