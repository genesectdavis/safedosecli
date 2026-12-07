# SafeDose Web — Integração 1.3.0

Este complemento acrescenta **um site responsivo em português** à API REST existente, usando HTML, CSS e JavaScript sem dependências de frontend. **Não substitui** os módulos de negócio nem altera a estrutura dos endpoints REST.

## Requisitos

- Repositório SafeDose na versão **1.2.1** (`main` atualizada).
- Python e dependências previamente instalados no projeto; Docker Desktop opcional.
- Branch separada `feature/web-interface`.

## Instalação (PowerShell, na raiz do repositório)

```powershell
# Garanta uma árvore de trabalho limpa antes de criar a branch.
git status
git switch main
git pull --ff-only origin main
git switch -c feature/web-interface

# Extraia o arquivo SafeDose_Web_v1.3.0.zip na raiz do repositório.
Expand-Archive -Path "$HOME\Downloads\SafeDose_Web_v1.3.0.zip" -DestinationPath . -Force

# Aplique as duas alterações mínimas de integração em src/api.py e Dockerfile.
python scripts/enable_web.py
```

Se a branch já existir, selecione-a com `git switch feature/web-interface` em vez de recriá-la. Se o ZIP estiver em outro local, corrija o caminho antes de executar `Expand-Archive`.

O script **não sobrescreve `src/api.py` nem o `Dockerfile`**: somente adiciona um import, registra o frontend ao fim do arquivo, copia os recursos web para a imagem e atualiza o VERSION/Compose/README. O script é idempotente.

## Testes de integração

Use o Python do seu ambiente virtual instalado. Por exemplo:

```powershell
$python = ".\.venv\Scripts\python.exe"
& $python -m pytest -q
& $python -m ruff check .
& $python -m bandit -q -r src -ll
```

Os testes originais permanecem e três novos testes verificam a homepage, os arquivos estáticos e a preservação dos endpoints REST.

## Executar sem Docker

```powershell
& $python -m uvicorn src.api:app --host 127.0.0.1 --port 8003
```

Acesse: **http://localhost:8003/** (site), **http://localhost:8003/docs** (Swagger), **http://localhost:8003/health** (versão). A porta 8003 foi escolhida para não conflitar com os containers existentes nas portas 8000/8001/8002.

## Executar com Docker

```powershell
docker build -t safedose-api:1.3.0 .
docker run -d --name safedose-web -p 127.0.0.1:8003:8000 `
  -e SAFEDOSE_DATA_FILE=/data/medications.json `
  -v safedose_web_data:/data safedose-api:1.3.0
Invoke-RestMethod http://localhost:8003/health
```

O volume `safedose_web_data` armazena os dados desta instalação à parte dos containers de demonstração antigos. Se já existir um container com o nome `safedose-web`, remova-o com segurança antes de criar outro.

## Arquivos adicionados

- `web/index.html`: painel principal, cadastro, listagem, busca, clima.
- `web/style.css`: visual responsivo e acessibilidade básica.
- `web/app.js`: integração com a API usando `fetch` e renderização segura com `textContent`.
- `src/web.py`: montagem estática na raiz da aplicação FastAPI.
- `tests/test_web.py`: três testes de integração.
- `scripts/enable_web.py`: atualização controlada dos arquivos existentes.

## Limites atuais

Este é um **projeto acadêmico de demonstração**, sem autenticação, auditoria, isolamento multiusuário ou verificação de doses. Não utilize informações médicas sensíveis e não o exponha na internet sem acrescentar mecanismos apropriados de segurança. O backend atual não tem rotas de editar, excluir ou desfazer a marcação de tomado; por isso, a interface não apresenta essas operações. O armazenamento utiliza JSON; recomenda-se volume persistente no Docker para evitar perda de registros ao substituir containers.
