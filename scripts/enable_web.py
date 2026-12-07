"""Integra o frontend SafeDose Web ao repositório existente sem sobrescrever api.py.

Executar uma vez, NA RAIZ do repositório, após criar a branch feature/web-interface:
    python scripts/enable_web.py
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = ROOT / "src" / "api.py"
DOCKERFILE = ROOT / "Dockerfile"
VERSION = ROOT / "VERSION"
COMPOSE = ROOT / "compose.yaml"
README = ROOT / "README.md"


def fail(message: str) -> None:
    print(f"ERRO: {message}", file=sys.stderr)
    raise SystemExit(1)


def main() -> None:
    if not all(path.exists() for path in (API, DOCKERFILE, VERSION)):
        fail("Execute o script dentro da pasta raiz do repositório SafeDose.")
    assets = ("index.html", "style.css", "app.js")
    if not all((ROOT / "web" / name).exists() for name in assets):
        fail("Arquivos web/ ausentes. Extraia o ZIP na raiz do repositório.")

    branch = subprocess.run(
        ["git", "branch", "--show-current"], cwd=ROOT,
        capture_output=True, text=True, check=False,
    )
    if branch.returncode == 0 and branch.stdout.strip() in {"main", "master"}:
        fail("Você está na main. Crie e selecione primeiro feature/web-interface.")

    current_version = VERSION.read_text(encoding="utf-8").strip()
    if current_version not in {"1.2.1", "1.3.0"}:
        fail(f"VERSION={current_version!r}. Esta integração pressupõe a base 1.2.1.")

    api = API.read_text(encoding="utf-8")
    if "register_web(app)" not in api:
        import_line = "from .weather import get_weather"
        if import_line not in api:
            fail(
                "Estrutura de imports de src/api.py não reconhecida; "
                "não alterei o arquivo."
            )
        new_import = import_line + "\nfrom .web import register_web"
        api = api.replace(import_line, new_import, 1)
        api += (
            "\n\n# Interface registrada após os endpoints REST.\n"
            "register_web(app)\n"
        )
        API.write_text(api, encoding="utf-8")
        print("OK: Interface registrada em src/api.py")
    else:
        print("OK: src/api.py já contém o registro da interface")

    docker = DOCKERFILE.read_text(encoding="utf-8")
    if "COPY web/ web/" not in docker:
        needle = "COPY src/ src/"
        if needle not in docker:
            fail("Dockerfile não reconhecido. Inclua manualmente COPY web/ web/.")
        docker = docker.replace(needle, needle + "\nCOPY web/ web/", 1)
        DOCKERFILE.write_text(docker, encoding="utf-8")
        print("OK: Arquivos web adicionados ao Dockerfile")

    VERSION.write_text("1.3.0\n", encoding="utf-8")
    print("OK: VERSION atualizado para 1.3.0")

    if COMPOSE.exists():
        compose = COMPOSE.read_text(encoding="utf-8")
        if "image: safedose-api:1.2.0" in compose:
            compose = compose.replace(
                "image: safedose-api:1.2.0", "image: safedose-api:1.3.0"
            )
            COMPOSE.write_text(compose, encoding="utf-8")
            print("OK: Tag da imagem no compose.yaml atualizada")

    if README.exists():
        readme = README.read_text(encoding="utf-8")
        readme = readme.replace("Versão: **1.2.0**", "Versão: **1.3.0**", 1)
        marker = "## Interface web (versão 1.3.0)"
        if marker not in readme:
            readme += "\n\n" + marker + "\n\n"
            readme += (
                "A interface web em HTML, CSS e JavaScript está disponível em "
                "`http://localhost:8000/` e é servida pela mesma aplicação FastAPI. "
                "Utiliza os endpoints existentes para listar, cadastrar e marcar "
                "medicamentos como tomados, além de consultar o clima. "
                "O Swagger continua em `http://localhost:8000/docs`. "
                "A versão 1.3.0 adiciona três testes de integração web. "
                "Acesse [WEB_SETUP.md](WEB_SETUP.md) para instruções "
                "de execução e limitações.\n"
            )
        README.write_text(readme, encoding="utf-8")
        print("OK: README atualizado com seção do site")

    print("\nIntegração concluída! Execute os testes e abra a interface no navegador.")


if __name__ == "__main__":
    main()
