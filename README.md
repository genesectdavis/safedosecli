# SafeDose — CLI + API REST | Integração DevOps

Versão: **1.3.0**  
Projeto original: **SafeDose CLI** (autor identificado no README anterior: Natan Davis).  
**Integrantes da dupla:** [preencher integrante 1] e [preencher integrante 2].

## 1. Objetivo

Aplicação demonstrativa para registrar horários de medicamentos, listar registros e marcá-los como tomados. O código original em Python foi reaproveitado para disponibilizar uma API REST e demonstrar Git, testes automatizados, integração contínua, geração de artefatos, implantação local e uma verificação de segurança.

> **Atenção:** este projeto é didático, não valida doses, não fornece aconselhamento médico e não deve ser exposto publicamente com dados reais. A API não possui autenticação; execute-a somente em ambiente de demonstração controlado.

## 2. Tecnologias

- Python 3.12; FastAPI; Uvicorn; Requests
- Pytest + HTTPX (testes)
- Ruff (análise estática de qualidade) e Bandit (verificação de segurança)
- Git, GitHub, GitHub Actions
- Docker, Docker Compose e GitHub Container Registry (GHCR)
- Open-Meteo (consulta meteorológica opcional; substituída por mocks nos testes)

## 3. Funcionalidades e endpoints

| Método | Endpoint | Finalidade |
|---|---|---|
| GET | `/health` | Verifica se a API está respondendo e informa a versão |
| GET | `/medications` | Lista medicamentos cadastrados |
| GET | `/medications/{id}` | Consulta um medicamento pelo índice |
| POST | `/medications` | Cadastra um medicamento |
| PATCH | `/medications/{id}/taken` | Marca medicamento como tomado |
| GET | `/weather` | Consulta temperatura externa via Open-Meteo |

Exemplo do corpo para `POST /medications`:

```json
{"name":"Exemplo","time":"08:00"}
```

As respostas incluem o índice `id`, o nome, o horário e a propriedade `taken`. Dados inválidos geram HTTP 422; medicamento inexistente gera HTTP 404. A API não fornece dados sensíveis nem informações de dosagem.

Documentação interativa automática: **http://localhost:8000/docs** (Swagger UI) e **http://localhost:8000/openapi.json**.

## 4. Executar localmente (PowerShell)

Abra o terminal na raiz do repositório:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m uvicorn src.api:app --reload
```

Se `py -3.12` não estiver disponível, utilize uma versão compatível do Python 3.11+ com `python -m venv .venv`.

Em outro terminal, teste:

```powershell
Invoke-RestMethod http://localhost:8000/health
Invoke-RestMethod -Method Post -Uri http://localhost:8000/medications `
  -ContentType 'application/json' -Body '{"name":"Exemplo","time":"08:00"}'
Invoke-RestMethod http://localhost:8000/medications
Invoke-RestMethod -Method Patch -Uri http://localhost:8000/medications/0/taken
```

**CLI original:** `python -m src.main`. A mesma lógica de negócios é utilizada pelo CLI e pela API. O CLI não implementava a consulta de clima no menu, embora a função `get_weather()` estivesse presente no projeto original.

**Armazenamento:** por padrão, os registros são gravados em `data.json` na raiz do projeto; esse arquivo é ignorado pelo Git. Defina `SAFEDOSE_DATA_FILE` para escolher outro destino, por exemplo:

```powershell
$env:SAFEDOSE_DATA_FILE = "$HOME\safedose-dados.json"
```

Se o `data.json` já estava versionado no repositório antigo, proteja os dados e remova-o **apenas do índice Git** antes de publicar: `git rm --cached data.json`. Isso não apaga o arquivo local.

## 5. Testes e qualidade

```powershell
python -m pytest -q
ruff check .
bandit -q -r src -ll
```

O projeto inclui **14 testes automatizados** de regras de negócio, persistência, API e clima. Cada teste utiliza arquivo temporário; as chamadas à Open-Meteo são simuladas. Portanto, o pipeline não precisa de conexão externa para validar o clima.

## 6. Docker e Compose: implantação local

Na raiz do projeto:

```powershell
docker compose up --build -d
docker compose ps
Invoke-RestMethod http://localhost:8000/health
docker compose logs safedose
```

Para interromper sem perder o volume de dados:

```powershell
docker compose down
```

**Não use `docker compose down -v` se quiser preservar os registros.** O serviço utiliza um volume `safedose_data` e expõe a porta somente em `127.0.0.1:8000`, evitando exposição a toda a rede.

## 7. Git, colaboração e Pull Requests

Estratégia: **GitHub Flow**.

1. `main` deve permanecer estável, integrada e com CI passando.
2. Cada integrante cria sua branch, por exemplo `feature/api` e `feature/docker`.
3. Commits descritivos, como `feat: adicionar endpoint de saude` ou `test: testar cadastro invalido`.
4. Cada branch é enviada para o GitHub e integrada por **Pull Request**, preferencialmente com revisão do outro integrante.
5. Preservar histórico de branches, commits, autores e PRs como evidência de colaboração.

## 8. Pipeline de CI/CD (`.github/workflows/ci.yml`)

Executa automaticamente em `push` e `pull_request`:

1. Checkout do repositório.
2. Preparação do Python 3.12 e instalação das dependências.
3. Análise estática do código com Ruff.
4. Verificação de segurança com Bandit.
5. Execução dos 14 testes Pytest; falhas interrompem o job.
6. Construção da imagem Docker identificada pelo SHA do commit.
7. Exportação da imagem como artefato `safedose-api-<SHA>` no GitHub Actions.
8. Em **push na branch `main`**, publicação no GHCR com tags `1.2.0`, `sha-<SHA>` e `latest`.

Para publicar no GHCR, as configurações do repositório devem permitir execução de Actions e escrita de pacotes pelo `GITHUB_TOKEN` (`packages: write`). Verifique as permissões da organização/repositório se a etapa de publicação apresentar erro. A imagem **não foi publicada por esta entrega de código**; a publicação só ocorrerá após um `push` autorizado para a `main` com o workflow executado no GitHub.

### Evidência de falha controlada (necessária para a avaliação)

1. Registre uma execução **bem-sucedida** do pipeline na branch de trabalho.
2. Em uma branch separada (`demo/falha-ci`), altere **temporariamente** um teste, por exemplo: em `tests/test_api.py`, mude a expectativa do status de criação de `201` para `200`.
3. Faça `commit` e `push`; o Pytest deverá falhar e impedir a construção do artefato. Guarde o link/captura da execução com falha.
4. Corrija a asserção de volta para `201`, faça outro commit e `push`. Guarde a execução verde e mostre no histórico a causa e a correção.
5. Integre apenas a versão corrigida por Pull Request.

Esta falha **ainda não foi executada no GitHub**; é um roteiro para a dupla produzi-la e documentá-la de verdade.

## 9. Entrega, deploy e rollback

**Construção** = criar imagem Docker a partir do código; **teste** = validar comportamentos e segurança; **entrega** = publicar a imagem versionada no GHCR; **implantação** = iniciar container usando a imagem entregue.

Para executar uma imagem publicada, defina `SAFEDOSE_IMAGE` com o nome real do repositório em **minúsculas**:

```powershell
$env:SAFEDOSE_IMAGE = "ghcr.io/USUARIO/REPOSITORIO:1.2.0"
docker compose -f compose.release.yaml pull
docker compose -f compose.release.yaml up -d
```

Para atualizar, publique uma versão nova (por exemplo `1.2.1`), modifique a variável para a nova tag e execute `pull` e `up -d` novamente. **Rollback:** mude a variável de volta para uma tag anterior, faça `pull` e `up -d`. O volume mantém os dados, mas migrações de schema não são implementadas neste projeto simples.

## 10. Observabilidade e segurança

- `GET /health` permite verificar disponibilidade da API (não garante funcionamento de serviços externos).
- Logs do Uvicorn e eventos de cadastro/atualização podem ser consultados com `docker compose logs`.
- Ruff identifica problemas de código; Bandit verifica padrões potencialmente inseguros no Python.
- `.gitignore` e `.dockerignore` evitam publicar dados locais, caches e arquivos `.env`.
- Contêiner executa como usuário não-root; porta publicada somente em loopback.
- Não adicionar segredos diretamente ao repositório. Se forem necessários, utilizar GitHub Secrets.

## 11. Evidências e entrega acadêmica

Cada integrante deverá fornecer ao Moodle:

- Link público ou acessível ao professor do repositório GitHub (com código, README e workflows).
- Capturas/links dos Pull Requests e do histórico de colaboração de ambos.
- Link/captura do CI **com sucesso** e **com falha real**, explicando o erro e a correção.
- Link/identificação da imagem versionada no GHCR e demonstração da API em Docker.
- PDF de evidências com tecnologias, estratégia de branches, pipeline, testes e deploy.
- Material de apresentação, se utilizado.

**Nota:** a dupla deve inserir seus nomes no README e produzir as evidências no GitHub. Este pacote é uma adaptação local; não representa execuções de CI, publicação no GHCR ou colaboração já realizadas.


## Interface web (versão 1.3.0)

A interface web em HTML, CSS e JavaScript está disponível em `http://localhost:8000/` e é servida pela mesma aplicação FastAPI. Utiliza os endpoints existentes para listar, cadastrar e marcar medicamentos como tomados, além de consultar o clima. O Swagger continua em `http://localhost:8000/docs`. A versão 1.3.0 adiciona três testes de integração web. Acesse [WEB_SETUP.md](WEB_SETUP.md) para instruções de execução e limitações.
