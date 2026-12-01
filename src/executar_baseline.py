"""Executa os baselines e registra informações do ambiente no contêiner."""
import json
import os
import platform
import time
from datetime import datetime, timezone
from importlib.metadata import distributions
from pathlib import Path

from src.baselines import run


def main() -> None:
    reports = Path("/app/reports")
    reports.mkdir(parents=True, exist_ok=True)
    inicio = time.perf_counter()
    run(runs_csv=reports / "runs.csv")
    duracao = time.perf_counter() - inicio
    ambiente = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "git_commit_imagem": os.environ.get("GIT_COMMIT", "desconhecido"),
        "python": platform.python_version(),
        "plataforma": platform.platform(),
        "dependencias": dict(sorted((d.metadata["Name"], d.version) for d in distributions())),
        "duracao_segundos": round(duracao, 3),
    }
    (reports / "environment.json").write_text(
        json.dumps(ambiente, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Tempo de execução: {duracao:.3f} segundos")


if __name__ == "__main__":
    main()
