# Reprodução dos baselines em contêiner

A [release base-v1.0](https://github.com/RodrigoBertipalha/projeto-ml-ods/releases/tag/base-v1.0)
contém a base processada. Após clonar o repositório, com GitHub CLI e Docker
instalados, execute na raiz do projeto, em Bash:

```bash
mkdir -p data/processed reports
gh release download base-v1.0 -R RodrigoBertipalha/projeto-ml-ods -p base_celula_ano.parquet -D data/processed
sha256sum data/processed/base_celula_ano.parquet
docker build --build-arg "GIT_COMMIT=$(git rev-parse HEAD)" -t projeto-ml-ods .
docker run --rm --volume "$PWD/data/processed:/app/data/processed:ro" --volume "$PWD/reports:/app/reports" projeto-ml-ods
```

O SHA-256 esperado é
`53204c087c38f4c468f3d05e22d0eebf66f94e2b7599525bcef487a6b566763a`.

As PR-AUCs esperadas são **0,1490** para persistência e **0,0785** para classe
majoritária, com tolerância absoluta de **0,0001** sobre os valores registrados
com quatro casas decimais. A primeira construção depende do download de
dependências e pode levar vários minutos; o tempo varia conforme a conexão e a
máquina. A execução dos baselines após a construção levou 0,232 segundo no teste
local com Podman; o tempo total inclui também a preparação da imagem e da base.

O workflow [Reprodução dos modelos](../.github/workflows/reproducao.yml) baixa
e verifica a base, constrói a imagem, executa os baselines e treina os três
modelos. Ele compara as PR-AUCs de teste dos modelos com os valores registrados
na tabela de resultados, usando tolerância absoluta de 0,001 sobre os valores
arredondados a três casas. Os registros e as tabelas são guardados como
artefatos. O workflow usa a base publicada e não reconstrói os dados brutos.

A execução usa a base processada indicada em `configs/base.yaml`. Prepare
`data/processed/base_celula_ano.parquet` antes de iniciar: a imagem não baixa os
dados nem constrói essa base. Na raiz do repositório, execute no Bash:

```bash
mkdir -p reports
docker build --build-arg "GIT_COMMIT=$(git rev-parse HEAD)" -t projeto-ml-ods .
docker run --rm --volume "$PWD/data/processed:/app/data/processed:ro" --volume "$PWD/reports:/app/reports" projeto-ml-ods
```

O contêiner executa os dois baselines sobre a base real. Os resultados são
acrescentados a `reports/runs.csv`; `reports/environment.json` é sobrescrito
com versões, hash informado na construção da imagem e duração dos baselines.
A duração também aparece na saída do comando. O hash identifica o commit usado
na construção, mas não registra alterações locais ainda não commitadas. Se o
argumento de construção for omitido, o hash será `desconhecido`.

A construção da imagem pode demorar e exige acesso às dependências.
