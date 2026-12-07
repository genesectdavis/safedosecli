# SafeDose Web 1.3.0

**Sistema demonstrativo de gerenciamento de medicamentos, com interface web, API REST e pipeline DevOps.**

[!\[SafeDose CI/CD](https://github.com/genesectdavis/safedosecli/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/genesectdavis/safedosecli/actions)

**Repositório:** https://github.com/genesectdavis/safedosecli  
**Versão atual:** `1.3.0`  
**Projeto original:** SafeDose CLI — crédito original mantido no histórico do projeto (README anterior: Natan Davis).  
**Integrantes:** Natan Davis, Davi Nakashima    > \*\*Uso educacional:\*\* a aplicação não realiza prescrição, cálculo nem validação de doses. Não oferece aconselhamento médico, autenticação ou isolamento entre usuários. Utilize somente dados fictícios e não exponha este serviço na internet sem medidas adicionais de segurança.

## 1\. Visão geral

O SafeDose começou como uma aplicação de linha de comando (CLI) em Python. Foi ampliado com uma **API REST em FastAPI** na série 1.2.x e, na versão **1.3.0**, recebeu uma interface web construída em **HTML, CSS e JavaScript**. O frontend e os endpoints são servidos pelo mesmo processo FastAPI.

### Funcionalidades

* Cadastrar medicamentos com nome e horário programado.
* Consultar e pesquisar medicamentos cadastrados.
* Marcar registros como tomados e acompanhar os totais de cadastrados, tomados e pendentes.
* Consultar informações meteorológicas pela integração com a Open-Meteo.
* Consultar a documentação Swagger/OpenAPI e verificar a disponibilidade pelo endpoint `/health`.
* Preservar dados entre reinicializações do container quando configurado um **volume Docker persistente**.

A interface da versão atual não oferece edição, exclusão, desfazer a marcação ou controle de usuários: essas operações não constam dos endpoints existentes.

## 2\. Tecnologias e organização

|Camada|Tecnologias|
|-|-|
|Backend|Python 3.12, FastAPI, Uvicorn|
|Frontend|HTML, CSS e JavaScript (`fetch`)|
|Dados|Arquivo JSON; caminho configurável por variável de ambiente|
|Serviços externos|Open-Meteo|
|Qualidade|Pytest, Ruff, Bandit|
|Integração e entrega|Git, GitHub, GitHub Actions|
|Containerização|Docker, Docker Compose, GitHub Container Registry (GHCR)|

```text
Navegador (HTML/CSS/JavaScript)
             |
             | HTTP / fetch
             v
      FastAPI (src/api.py)
        |      |      |
        |      |      +--> /weather --> Open-Meteo
        |      +---------> /health
        +----------------> /medications --> armazenamento JSON
             |
             +--> entrega os arquivos estáticos de web/
```

Arquivos relevantes:

* `src/api.py`: rotas REST e integração com a interface.
* `src/web.py`: disponibilização dos arquivos estáticos.
* `src/medication.py` e `src/storage.py`: regras e armazenamento dos medicamentos.
* `src/weather.py`: consulta meteorológica.
* `web/index.html`, `web/style.css` e `web/app.js`: interface web.
* `tests/`: testes automatizados, inclusive os três testes web.
* `.github/workflows/ci.yml`: pipeline CI/CD.
* `Dockerfile`, `compose.yaml` e `compose.release.yaml`: containerização e implantação.
* `WEB\_SETUP.md`: detalhes sobre a integração da interface.

## 3\. Endpoints da API REST

|Método|Rota|Finalidade|
|-|-|-|
|`GET`|`/health`|Estado do serviço e versão|
|`GET`|`/medications`|Lista medicamentos|
|`POST`|`/medications`|Cadastra medicamento|
|`GET`|`/medications/{medication\_id}`|Consulta medicamento específico|
|`PATCH`|`/medications/{medication\_id}/taken`|Marca medicamento como tomado|
|`GET`|`/weather`|Obtém temperatura externa|

Exemplo de cadastro:

```json
{"name": "Medicamento de Teste", "time": "08:00"}
```

A aplicação também disponibiliza a **homepage `/`** e recursos estáticos da interface. A documentação interativa permanece em `/docs`.

## 4\. Executar localmente com Python

Na raiz do repositório, usando **PowerShell**:

```powershell
py -3.12 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m uvicorn src.api:app --host 127.0.0.1 --port 8000
```

Caso o lançador `py -3.12` não esteja disponível, use uma instalação compatível de Python 3.11 ou superior para criar o ambiente virtual.

Acesse:

* **Site:** http://localhost:8000/
* **Swagger:** http://localhost:8000/docs
* **Health check:** http://localhost:8000/health

A CLI original continua acessível por `python -m src.main`.

### Testar endpoints no PowerShell

```powershell
Invoke-RestMethod http://localhost:8000/health
Invoke-RestMethod http://localhost:8000/medications
Invoke-RestMethod -Method Post http://localhost:8000/medications `
  -ContentType 'application/json' `
  -Body '{"name":"Medicamento de Teste","time":"08:00"}'
```

O armazenamento é feito em JSON. Para escolher o arquivo, defina `SAFEDOSE\_DATA\_FILE` antes de iniciar o serviço.

## 5\. Testes automatizados, qualidade e segurança

Instale as dependências de desenvolvimento e execute:

```powershell
python -m pytest -q
python -m ruff check .
python -m bandit -q -r src -ll
```

**Resultados validados na versão 1.3.0:**

* **Pytest:** 17 testes aprovados (14 originais + 3 de integração web).
* **Ruff:** `All checks passed!`.
* **Bandit:** sem alertas com os parâmetros utilizados (`-ll`, severidade média/alta).

O Pytest apresentou um aviso de depreciação relacionado à integração `starlette.testclient`/`httpx`; o aviso **não impediu a aprovação dos 17 testes**.

## 6\. Executar no Docker

### Opção A — Build local com Docker Compose

```powershell
docker compose up --build -d
docker compose ps
Invoke-RestMethod http://localhost:8000/health
```

Para encerrar sem eliminar o volume de dados:

```powershell
docker compose down
```

**Não use `docker compose down -v` caso deseje preservar o volume.**

### Opção B — Imagem oficial publicada no GHCR

Imagem da versão 1.3.0:

```text
ghcr.io/genesectdavis/safedosecli:1.3.0
```

Para baixar e executar em uma porta alternativa (exemplo `8004`):

```powershell
docker pull ghcr.io/genesectdavis/safedosecli:1.3.0

docker run -d --name safedose-ghcr-web `
  -p 127.0.0.1:8004:8000 `
  -e SAFEDOSE\_DATA\_FILE=/data/medications.json `
  -v safedose\_ghcr\_web\_data:/data `
  ghcr.io/genesectdavis/safedosecli:1.3.0

Invoke-RestMethod http://localhost:8004/health
```

Depois, abra o site em **http://localhost:8004/** e o Swagger em **http://localhost:8004/docs**.

> Se já existir um container chamado `safedose-ghcr-web`, não execute um segundo `docker run` com esse nome. Confira seu estado com `docker ps -a` e use `docker start` ou `docker restart` conforme necessário.

### Persistência após reinicialização

O volume nomeado mantém os registros independentemente do ciclo de vida do processo no container.

```powershell
docker restart safedose-ghcr-web
Invoke-RestMethod http://localhost:8004/health
```

Após recarregar a interface, os dados previamente cadastrados devem continuar visíveis. Na demonstração acadêmica, **dois registros fictícios permaneceram marcados como tomados** após o reinício.

## 7\. Pipeline GitHub Actions (CI/CD)

Workflow: [`.github/workflows/ci.yml`](https://github.com/genesectdavis/safedosecli/blob/main/.github/workflows/ci.yml).

O pipeline é acionado por `push` e `pull\_request`. Suas etapas incluem:

1. Checkout do repositório e preparação do Python 3.12.
2. Instalação das dependências.
3. Verificação de qualidade com Ruff.
4. Análise estática de segurança com Bandit.
5. Execução dos testes Pytest.
6. Construção da imagem Docker e disponibilização como artefato versionado pelo SHA.
7. Em `push` na branch `main`, autenticação e publicação no GHCR com tags de versão, `sha-<commit>` e `latest`.

**Evidências registradas no GitHub Actions:**

|Execução|Resultado|Finalidade|
|-|-|-|
|`#19`|Sucesso|Pipeline inicial da API REST|
|`#21`|Falha proposital|Regressão controlada: `/health` retornou `maintenance` em vez de `ok`|
|`#22`|Sucesso|Reversão da regressão e recuperação do CI|
|`#29`|Sucesso|Integração da versão 1.2.1 na `main`|
|`#32`|Sucesso|Integração e publicação do SafeDose Web 1.3.0 na `main`|

[Consultar o histórico de execuções](https://github.com/genesectdavis/safedosecli/actions).

## 8\. Git, Pull Requests e versionamento

O projeto utiliza branches de trabalho, commits descritivos e Pull Requests. Exemplos do histórico:

* [PR #3 — API REST e pipeline DevOps](https://github.com/genesectdavis/safedosecli/pull/3)
* [PR #4 — Integração da API 1.2.0 à main](https://github.com/genesectdavis/safedosecli/pull/4)
* [PR #5 — Versão 1.2.1](https://github.com/genesectdavis/safedosecli/pull/5)
* [PR #6 — Interface web 1.3.0](https://github.com/genesectdavis/safedosecli/pull/6)

A branch `demo/ci-failure` foi utilizada apenas para demonstrar uma falha controlada, sem incorporar a regressão à `main`.

Atribuição de tarefas, revisões e autores de commits devem refletir a participação efetiva de cada integrante; não se deve registrar revisão que não ocorreu.

## 9\. Deploy, atualização e rollback

Foi demonstrada a atualização **1.2.0 → 1.2.1** e o retorno **1.2.1 → 1.2.0**, utilizando imagens previamente publicadas e o endpoint `/health` para verificar a versão ativa na porta `8001`.

Para reproduzir o procedimento em ambiente de demonstração **sem dados a preservar**, substitua o container por uma imagem versionada. Por exemplo:

```powershell
docker stop safedose-ghcr
docker rm safedose-ghcr
docker run -d --name safedose-ghcr -p 127.0.0.1:8001:8000 `
  ghcr.io/genesectdavis/safedosecli:1.2.1
Invoke-RestMethod http://localhost:8001/health
```

O retorno à versão 1.2.0 utiliza a mesma sequência de `stop`, `rm` e `run`, alterando apenas a tag para `:1.2.0`.

**Atenção:** esta demonstração comprova rollback da **versão do serviço**, não rollback do armazenamento. Em ambientes com dados, utilize um volume persistente e uma estratégia específica de backup e migração de dados.

## 10\. Observabilidade, segurança e limites

* O endpoint `/health` informa disponibilidade da API e número de versão, mas não substitui monitoramento completo.
* Logs podem ser consultados com `docker logs safedose-ghcr-web` ou `docker compose logs`.
* `Ruff` e `Bandit` realizam verificações estáticas, não uma auditoria integral de segurança.
* Use a porta `127.0.0.1` para testes locais e não exponha o serviço à internet.
* O JSON e o volume Docker destinam-se a dados fictícios, sem autenticação e sem garantia de adequação clínica.

## 11\. Evidências e entrega acadêmica

O relatório PDF de evidências documenta as execuções do GitHub Actions, a falha controlada e sua correção, os testes automatizados, a publicação no GHCR, a implantação, o rollback, o dashboard e a persistência após `docker restart`.



