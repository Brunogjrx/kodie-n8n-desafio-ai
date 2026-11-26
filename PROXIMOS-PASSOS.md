# Próximos passos (anotado em 26/11/2026)

## ✅ Já feito
- API FastAPI pronta e testada com o Gemini real: os 6 chamados de `exemplos/chamados.json` foram classificados corretamente (respostas em `exemplos/resultados.json`).
- 5 testes automatizados passando (`pytest`).
- Prompt ajustado em `prompts/resumo_chamado.md`.
- `.env` criado, com a chave. Modelos: `gemini-3.5-flash-lite` (principal) e `gemini-3.1-flash-lite` (reserva).
  - Não use `gemini-2.5-flash` (indisponível para contas novas) nem `gemini-3.5-flash` (cota gratuita esgotou nos testes e costuma ficar sobrecarregado).
- Fluxo do n8n pronto em `n8n/fluxo.json` (ainda não importado nem testado).
- README com as 7 seções e a saída real da API.
- Dockerfile e docker-compose.yml (ainda não testados).

## ⏳ Falta fazer 

 colocar a chave api do gemini
1. **README, seção 1:** escrever com suas palavras, em 3 ou 4 frases, de onde veio a ideia (procure por `TODO`).
2. **Subir o n8n:** `docker compose up --build` sobe a API e o n8n juntos. Ou rode só o n8n com `npx n8n`, com a API rodando à parte.
3. **Importar o fluxo:** no n8n, Workflows → Import from File → `n8n/fluxo.json`.
   - Ajuste a URL do nó HTTP Request conforme onde a API está rodando (as opções estão no README, em "Importando o fluxo no n8n").
4. **Testar o fluxo:** envie um chamado para `http://localhost:5678/webhook-test/chamados` (o comando está no README) e confira se ele fica todo verde.
   - Teste também com a API desligada, para ver o caminho de erro.
5. **(Opcional)** Trocar os nós "Fila Urgente/Normal/Baixa" por Google Sheets, Notion ou Discord, para ter um registro real.
6. **Prints:** são 9, em `docs/prints/`, com os nomes que já estão na tabela da seção 7 do README.
7. **Testar o Docker:** `docker compose up --build`, depois abrir http://localhost:8000/docs e http://localhost:5678.
8. **Git:**
   - `git init`, depois `git status`;
   - confira que o `.env` **não** aparece;
   - commit, criar o repositório no GitHub, push.
9. **Checklist final:** está no fim do `ROTEIRO-DESAFIO.md`, seção 8. Envie o link do repositório.

## Como retomar
```powershell
.venv\Scripts\activate
uvicorn app.main:app --reload --port 8000
```
Teste em http://localhost:8000/docs.
