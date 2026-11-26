# Resumo de Chamados de Suporte com IA

Desafio KODIE: IA e Automação, caso **4.2 Resumo**.

Uma API em FastAPI recebe o texto de um chamado de suporte, usa o **Google Gemini** para gerar um resumo estruturado (título, resumo, categoria, prioridade, próxima ação…) e um fluxo no **n8n** usa esse resultado para encaminhar o chamado para a fila correta.

---

## 1. Apresentação da ideia

A ideia surgiu da necessidade de agilizar a triagem em ambientes com muitos chamados e pouca capacidade para ler cada mensagem com calma. Este projeto transforma pedidos em texto livre em dados estruturados, atribui prioridade e sugere um setor responsável. A automação no n8n facilita uma primeira organização rápida, enquanto a API mantém a classificação centralizada e validada.

## 2. Problema escolhido

Chamados de suporte chegam em texto livre: longos, sem estrutura, misturando desabafo, contexto e o problema real. O atendente precisa ler tudo para descobrir **o que** está acontecendo, **quão urgente** é e **o que fazer primeiro**. Com volume alto, chamados críticos ficam esperando atrás de dúvidas simples.

## 3. Solução proposta e o papel da IA

A IA atua como um **analista de triagem**: lê o chamado e devolve um JSON padronizado com:

| Campo | Conteúdo |
|---|---|
| `titulo` | frase curta que identifica o caso |
| `resumo` | 2 ou 3 frases objetivas |
| `categoria` | `acesso`, `financeiro`, `tecnico`, `duvida`, `sugestao` ou `outro` |
| `prioridade` | `alta`, `media` ou `baixa`, com critérios definidos no prompt |
| `sentimento_cliente` | `positivo`, `neutro` ou `negativo` |
| `problema_principal` | o problema central em uma frase |
| `passos_ja_tentados` | o que o cliente já fez (evita sugerir de novo) |
| `informacoes_faltantes` | o que o atendente precisa perguntar |
| `proxima_acao_sugerida` | por onde começar |
| `justificativa_prioridade` | por que essa prioridade |

A API **valida** a resposta da IA com Pydantic (tipos e valores permitidos). Se vier fora do formato, tenta de novo uma vez; se falhar de novo, devolve um erro 502 claro. Textos que não são chamados (spam, texto sem sentido) retornam 422.

O n8n usa a `prioridade` para direcionar o chamado: fila urgente (até 1h), normal (até 8h) ou baixa (até 48h).

## 4. Tecnologias utilizadas

- **Python 3.12+** e **FastAPI** (API e documentação Swagger em `/docs`)
- **Pydantic** (validação da entrada e da saída da IA)
- **Google Gemini** via SDK `google-genai`, com saída estruturada (`response_schema`) e temperatura 0.2
- **n8n** (orquestração do fluxo)
- **Docker / Docker Compose** (opcional)
- **pytest** (testes da API com a IA simulada)

## 5. Funcionamento do sistema

```
 Cliente / formulário
        │  POST /webhook/chamados  { "texto": "..." }
        ▼
 ┌──────────────── n8n ────────────────────────────────────────────┐
 │ Webhook → Edit Fields → HTTP Request ──┬─(ok)──► Switch         │
 │                         (normaliza)     │         ├─ alta  → Fila Urgente ─┐
 │                                         │         ├─ media → Fila Normal  ─┼► Respond (200)
 │                                         │         └─ baixa → Fila Baixa   ─┘
 │                                         └─(erro)► Registrar Falha → Respond (502)
 └─────────────────────────┬───────────────────────────────────────┘
                           │ POST /chamados/resumir
                           ▼
                ┌──── API FastAPI ────┐        ┌─────────────┐
                │ valida entrada      │──────► │ Gemini      │
                │ prompt de prompts/  │ ◄──────│ (JSON)      │
                │ valida saída (1 retry)│      └─────────────┘
                └─────────────────────┘
```

### Estrutura

```
app/            código da API (main.py, ai.py, schemas.py, config.py)
prompts/        prompt do sistema (resumo_chamado.md)
n8n/            fluxo exportado (fluxo.json)
exemplos/       chamados de teste
docs/prints/    capturas de tela
tests/          testes automatizados
```

### Exemplo de entrada e saída

Entrada:

```json
{ "texto": "URGENTE: o PDV das 3 lojas parou de funcionar às 9h, aparece 'falha de conexão com o servidor'. Reiniciamos os computadores e o roteador e nada. Estamos sem vender nada desde então." }
```

Saída:

```json
{
  "titulo": "PDV fora do ar em três lojas por falha de conexão",
  "resumo": "O ponto de venda das três lojas está inoperante desde as 9h com falha de conexão com o servidor, impedindo todas as vendas.",
  "categoria": "tecnico",
  "prioridade": "alta",
  "sentimento_cliente": "negativo",
  "problema_principal": "Falha de conexão com o servidor impedindo o funcionamento do PDV em três lojas.",
  "passos_ja_tentados": ["Reiniciar os computadores", "Reiniciar o roteador"],
  "informacoes_faltantes": ["Endereço IP ou identificação das lojas afetadas", "Mensagem de erro exata exibida no terminal"],
  "proxima_acao_sugerida": "Verificar o status do servidor central e a conectividade de rede com as três lojas.",
  "justificativa_prioridade": "Cliente totalmente impedido de vender em várias unidades com sistema fora do ar.",
  "modelo": "gemini-3.5-flash-lite",
  "tamanho_original": 181,
  "tamanho_resumo": 123
}
```

Os 6 chamados de teste (alta, média, baixa, ambíguo e sem sentido) e as respostas reais da IA estão em [exemplos/resultados.json](exemplos/resultados.json). Todos foram classificados corretamente, e o texto sem sentido retornou 422.

### Códigos de resposta

| Código | Quando |
|---|---|
| 200 | resumo gerado e validado |
| 422 | texto vazio, curto demais ou que não é um chamado |
| 502 | a IA respondeu fora do formato duas vezes |
| 503 | chave do Gemini ausente/inválida ou falha de rede |

## 6. Como executar

### Pré-requisitos
- Python 3.12+
- Uma chave do Gemini: https://aistudio.google.com/apikey
- n8n (via Docker ou `npx n8n`)

### Passo a passo (sem Docker)

```bash
# 1. ambiente
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux/macOS
pip install -r requirements.txt

# 2. configuração
cp .env.example .env            # e preencha GEMINI_API_KEY

# 3. subir a API
uvicorn app.main:app --reload --port 8000
```

Conteúdo do `.env.example`:

```env
GEMINI_API_KEY=
GEMINI_MODEL=gemini-3.5-flash-lite
GEMINI_FALLBACK_MODEL=gemini-3.1-flash-lite
GEMINI_TEMPERATURE=0.2
GEMINI_TIMEOUT=30
```

**Resiliência:** cada chamada ao Gemini tem tempo limite. Erros temporários do Google (429/503, "high demand") geram uma nova tentativa após 3s e, se persistirem, a API usa o modelo reserva (`GEMINI_FALLBACK_MODEL`). Erros definitivos, como chave inválida, falham na hora com uma mensagem clara.

### Como testar

```bash
curl http://localhost:8000/health

curl -X POST http://localhost:8000/chamados/resumir \
  -H "Content-Type: application/json" \
  -d "{\"texto\": \"Fui cobrado duas vezes no cartão pela mensalidade de novembro. Preciso do estorno, minha fatura fecha amanhã.\"}"
```

Ou abra http://localhost:8000/docs e teste pelo Swagger. Outros chamados de exemplo, incluindo um ambíguo e um sem sentido, estão em [exemplos/chamados.json](exemplos/chamados.json).

Testes automatizados (não gastam a cota da IA):

```bash
pytest
```

### Importando o fluxo no n8n

1. No n8n: **Workflows → Import from File** → `n8n/fluxo.json`.
2. No nó **HTTP Request - API de Resumo**, ajuste a URL:
   - API e n8n no mesmo `docker compose`: `http://api:8000/chamados/resumir` (padrão do arquivo)
   - n8n em Docker e API rodando no Windows: `http://host.docker.internal:8000/chamados/resumir`
   - n8n via `npx` (fora do Docker): `http://localhost:8000/chamados/resumir`
3. Ative o fluxo (ou use **Test workflow**) e envie:

```bash
curl -X POST http://localhost:5678/webhook-test/chamados \
  -H "Content-Type: application/json" \
  -d "{\"texto\": \"O PDV das 3 lojas parou às 9h e estamos sem vender.\", \"cliente\": \"Loja Centro\"}"
```

> Os nós "Fila Urgente/Normal/Baixa" marcam a fila e o SLA. Para um registro real, troque-os (ou adicione depois deles) por Google Sheets, Notion, Trello ou um webhook do Discord.

### Rodando com Docker

```bash
cp .env.example .env     # preencha a chave
docker compose up --build
```

- API: http://localhost:8000/docs
- n8n: http://localhost:5678 (importe o fluxo; a URL `http://api:8000` já funciona dentro do compose)

## 7. Documentação do fluxo

> ✏️ **TODO:** salve os prints em `docs/prints/` com estes nomes, e eles aparecem aqui automaticamente.

| Print | Legenda |
|---|---|
| ![Fluxo completo](docs/prints/01-fluxo-completo.png) | Fluxo completo com todos os nós conectados |
| ![Execução](docs/prints/02-execucao-sucesso.png) | Execução bem-sucedida (fluxo todo verde) |
| ![Webhook](docs/prints/03-no-webhook.png) | Webhook: recebe `POST /chamados` e responde pelo nó Respond |
| ![Edit Fields](docs/prints/04-no-edit-fields.png) | Edit Fields: normaliza a entrada para `{ texto, cliente, recebido_em }` |
| ![HTTP Request](docs/prints/05-no-http-request.png) | HTTP Request: chama a API, com saída de erro ligada ao "Registrar Falha" |
| ![Switch](docs/prints/06-no-switch.png) | Switch: separa por `prioridade` (alta / media / baixa) |
| ![Saídas](docs/prints/07-saidas.png) | Saídas: fila e SLA de acordo com a prioridade |
| ![Antes da IA](docs/prints/08-dados-antes-ia.png) | Dados de entrada, antes da IA |
| ![Depois da IA](docs/prints/09-dados-depois-ia.png) | Dados de saída, depois da IA |
