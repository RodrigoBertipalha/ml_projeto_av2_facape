# Execução preliminar dos baselines em contêiner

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
