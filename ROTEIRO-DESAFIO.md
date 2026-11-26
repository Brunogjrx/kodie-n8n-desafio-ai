# Roteiro do Desafio KODIE: IA e Automação

Guia para implementar o desafio do zero, com a sua própria solução. Cada etapa diz **o que** fazer e **o que conferir**. As decisões de código e de prompt são suas.

Caso sugerido: **4.3 Organização de Tarefas** (a IA lê pedidos de atividades, define a prioridade e organiza a fila). Se preferir outro caso (4.2 Resumo ou 4.4 FAQ), a estrutura é a mesma: só mudam o prompt e o formato do JSON.

---

## 0. Antes de começar (15 min)

- [ ] Escolha o caso e escreva, em 3 ou 4 frases, **de onde veio a ideia** (vai para o README).
- [ ] Defina o **formato de saída** da IA antes de escrever código. Exemplo para tarefas:
  - `titulo`, `descricao_resumida`, `prioridade` (alta/média/baixa), `prazo_estimado`, `responsavel_sugerido` (setor), `justificativa`
- [ ] Escolha a stack: **Python + FastAPI** ou **Node + Express**.
- [ ] Escolha a API de IA e gere a chave. Ela vai **só** no `.env`, nunca no Git.

## 1. Estrutura do repositório

```
meu-projeto/
├── app/                 # código da API
├── prompts/             # prompt do sistema em arquivo separado
├── n8n/                 # JSON exportado do fluxo
├── docs/prints/         # capturas de tela
├── .env.example
├── .gitignore           # incluir .env
├── requirements.txt / package.json
├── Dockerfile           # opcional
├── docker-compose.yml   # opcional
└── README.md
```

## 2. API (1 a 2 h)

- [ ] Rota `GET /health` que retorna `{"status": "ok"}`.
- [ ] Rota `POST /tarefas/analisar` que recebe `{ "texto": "..." }` (ou uma lista de pedidos).
- [ ] Validação de entrada: texto vazio retorna 400 / 422.
- [ ] Chamada ao modelo de IA com:
  - prompt do sistema lido de `prompts/`
  - temperatura baixa (0 a 0.3), para a saída ser consistente
  - modo JSON / saída estruturada, se a API oferecer
- [ ] **Validar a resposta da IA** (Pydantic no FastAPI, Zod ou checagem manual no Express). Se o JSON vier inválido ou com prioridade fora da lista, tente de novo uma vez ou retorne um erro claro.
- [ ] Teste com `curl` ou Postman e **salve um exemplo de entrada e saída** para o README.

**Conferir:** a mesma entrada gera sempre o mesmo formato? Um texto sem sentido gera erro tratado, e não uma exceção crua?

## 3. Prompt estruturado (30 min)

O prompt deve conter, nesta ordem:
1. **Papel**: quem a IA é (ex.: assistente de triagem de uma equipe de suporte/operações).
2. **Tarefa**: o que fazer com o texto recebido.
3. **Critérios**: o que torna algo de prioridade alta, média ou baixa (impacto, urgência, prazo citado).
4. **Formato de saída**: o JSON exato, com os valores permitidos em cada campo.
5. **Regras**: "responda apenas com JSON", "se não houver informação, use null".
6. **1 ou 2 exemplos** (few-shot).

Teste com pelo menos 5 pedidos diferentes, incluindo um ambíguo.

## 4. Fluxo no n8n (1 a 2 h)

Sugestão de nós:

| # | Nó | Função |
|---|----|--------|
| 1 | **Webhook** (ou Schedule + leitura de planilha/e-mail) | recebe os pedidos |
| 2 | **Edit Fields (Set)** | normaliza a entrada para `{ texto }` |
| 3 | **HTTP Request** | chama `POST /tarefas/analisar` da sua API |
| 4 | **Switch / IF** | separa por `prioridade` |
| 5 | **Saídas** (Google Sheets, Notion, Trello, e-mail ou Discord) | registra ou avisa conforme a prioridade |
| 6 | **Respond to Webhook** | devolve o resultado para quem chamou |

- [ ] Se o n8n estiver em Docker e a API fora dele, use `http://host.docker.internal:PORTA` no HTTP Request. Se os dois estiverem no mesmo compose, use o nome do serviço.
- [ ] Trate o erro: ligue a saída de erro do HTTP Request a um nó que registre a falha.
- [ ] Exporte o fluxo (`...` → Download) para `n8n/fluxo.json`. **Remova as credenciais antes de exportar.**

## 5. Prints obrigatórios (30 min)

Salve em `docs/prints/`, cada um com uma legenda curta no README:
- [ ] Fluxo completo, com todos os nós conectados
- [ ] Uma execução bem-sucedida (o fluxo todo verde)
- [ ] A configuração de **cada** nó (Webhook, Edit Fields, HTTP Request, Switch, saídas)
- [ ] Os dados de entrada e saída nas etapas principais (antes e depois da IA)

## 6. README.md (45 min)

As seções exigidas, nesta ordem:
1. Apresentação da ideia
2. Problema escolhido
3. Solução proposta (e o papel da IA)
4. Tecnologias utilizadas
5. Funcionamento do sistema (API → IA → automação; um diagrama simples ajuda)
6. Como executar (passo a passo + `.env.example`)
7. Documentação do fluxo (os prints com legendas)

## 7. Docker (opcional, conta como diferencial)

- [ ] `Dockerfile` da API
- [ ] `docker-compose.yml` com dois serviços, `api` e `n8n` (imagem `n8nio/n8n`, porta 5678, volume para os dados)
- [ ] Seção "Rodando com Docker" no README

## 8. Checklist final antes de enviar

- [ ] `git log` não contém `.env` nem chaves (procure no histórico: `git log -p | grep -i key`)
- [ ] O projeto roda do zero seguindo só o README
- [ ] O JSON do n8n está no repositório
- [ ] Todos os prints aparecem no GitHub
- [ ] O link do repositório foi enviado

---

**Estimativa total:** cerca de 5 a 7 horas sem Docker, 1 a 2 horas a mais com Docker.
