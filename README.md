# Previsão de risco de desmatamento na Caatinga (ODS 15)

Projeto Integrador de Machine Learning — FACAPE, 2026.2.

## Configuração (uma vez por clone)

O ambiente Docker usa Python 3.13. Para usar a mesma versão localmente,
instale Python 3.13 e crie o ambiente virtual com esse interpretador:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
git config core.hooksPath .githooks   # ativa o bloqueio de arquivos > 20 MB no commit
```

O comando de ativação acima é para Bash no Linux. A instalação das dependências
foi verificada no contêiner com Python 3.13.

Os dados (`data/raw/`, `data/interim/`, `data/processed/`) nunca são versionados.

## Objetivo

O projeto está vinculado ao **ODS 15 — Vida Terrestre**, em especial às metas 15.2 (combate ao desmatamento) e 15.3 (combate à desertificação e recuperação de terras degradadas). Busca avaliar se modelos de aprendizado de máquina conseguem prever o risco anual de desmatamento em Petrolina (PE) e Juazeiro (BA) com PR-AUC superior à de uma linha de base por persistência.

A intenção é apoiar órgãos ambientais na priorização de células para análise por imagens de satélite, conforme um limiar definido na validação. Consulte a [proposta](docs/proposta.md) e as [decisões técnicas](docs/decisoes-tecnicas.md).

## Dados

O estudo utiliza células de 1 km² e rótulos anuais de 2017 a 2025. O alvo indica incremento de desmatamento PRODES de pelo menos 1 hectare na célula e no ano. As fontes utilizadas no recorte de teste são:

- **PRODES Caatinga (INPE/TerraBrasilis):** incrementos anuais e desmatamento acumulado.
- **MapBiomas Coleção 10:** cobertura e uso da terra; dados sob licença CC BY 4.0, exportados pelo Google Earth Engine.
- **Programa Queimadas (INPE):** focos de queimadas do satélite de referência.
- **IBGE, via geobr:** limites municipais para construção da grade.

A base completa acrescenta precipitação do **CHIRPS** e distância a vias principais do **OpenStreetMap**, com o controle de vazamento descrito nas [decisões técnicas](docs/decisoes-tecnicas.md). Origens, arquivos e hashes das fontes utilizadas estão em [fontes de dados](docs/fontes-de-dados.md); cada coluna da base está descrita no [dicionário de dados](docs/dicionario-de-dados.md).

### Licenças dos dados

A licença MIT do repositório vale para o código, não para os dados. Cada base mantém a sua:

| Base | Licença | Atribuição |
|---|---|---|
| PRODES Caatinga (INPE/TerraBrasilis) | CC BY-SA 4.0 | INPE, Programa BiomasBR/PRODES |
| Focos de queimada (INPE/BDQueimadas) | Dados abertos do INPE (licença específica não indicada na página de download) | INPE, Programa Queimadas |
| MapBiomas Coleção 10 | CC BY 4.0 | Projeto MapBiomas; Souza et al. (2020) |
| CHIRPS v2.0 | Domínio público (CC0) | Climate Hazards Center/UCSB; Funk et al. (2015) |
| OpenStreetMap (Geofabrik) | ODbL 1.0 | © OpenStreetMap contributors |
| Malha municipal (IBGE, via geobr) | Dados públicos do IBGE | IBGE |

A base derivada (`data/processed/`) herda as cláusulas de compartilhamento pela mesma licença do PRODES (CC BY-SA 4.0) e do OSM (ODbL) se for redistribuída.

**LGPD:** a base não contém dados pessoais. Cada linha é uma célula de terreno de 1 km² num ano, sem informação sobre proprietários, ocupantes ou qualquer pessoa identificável; por isso a LGPD (Lei 13.709/2018) não se aplica. A [base processada está publicada na release base-v1.0](https://github.com/RodrigoBertipalha/projeto-ml-ods/releases/tag/base-v1.0), que informa as condições de atribuição e compartilhamento das fontes.

## Estrutura do repositório

```text
configs/              Configurações do projeto
data/raw/             Dados brutos locais
data/processed/       Dados processados locais
src/data/             Obtenção e preparação dos dados
src/features/         Construção de atributos
src/models/           Modelagem
src/evaluation/       Avaliação
notebooks/            Análises exploratórias
experiments/          Registros de experimentos
reports/figures/      Figuras geradas
reports/tables/       Tabelas geradas
article/              Artigo
docs/                 Proposta, fontes e decisões técnicas
slides/               Apresentação
```

Os resultados e registros de experimentos estão em `reports/` e `experiments/`.

## Reprodução

MapBiomas e CHIRPS são exportados manualmente no Google Earth Engine
([MapBiomas](src/data/gee_mapbiomas.js) e [CHIRPS](src/data/gee_chirps.js))
e copiados para `data/raw/mapbiomas/` e `data/raw/chirps/`. Os demais dados são
baixados e conferidos pelo script `src/data/download.py`, que cria apenas arquivos
ausentes e verifica seus hashes. Consulte [fontes de dados](docs/fontes-de-dados.md).

### Ambiente em contêiner

O Docker prepara o ambiente Python 3.13 com dependências fixadas. A execução padrão
avalia os baselines com a base processada e registra os resultados e o ambiente;
consulte [execução dos baselines](docs/docker-t13.md) para os comandos e os
volumes necessários. A semente usada é definida em `configs/base.yaml`. A imagem
não inclui dados. Depois de obter os dados brutos, monte a pasta `data` para gerar a
grade e a base processada e preservá-las no computador:

```bash
docker run --rm -v "$(pwd)/data:/app/data" projeto-ml-ods make data
```

`make data` executa `src/data/grade.py` e `src/features/construir_base.py`; a
malha municipal é baixada via `geobr`. Para obter as fontes e gerar o dicionário
fora do contêiner, consulte os comandos abaixo:

```bash
python src/data/download.py
python src/data/dicionario.py
```

`make train` treina e avalia os modelos usando a base processada configurada em
`configs/base.yaml`. No contêiner, monte também `experiments/` e `reports/` para
preservar os registros e as tabelas. Na raiz do projeto, em Bash:

```bash
mkdir -p data/processed experiments reports
docker run --rm -v "$PWD/data/processed:/app/data/processed:ro" \
  -v "$PWD/experiments:/app/experiments" -v "$PWD/reports:/app/reports" \
  projeto-ml-ods make train
```

O treinamento completo pode demorar; ele acrescenta registros a
`experiments/runs.csv` e atualiza tabelas em `reports/tables/`. A comparação
inclui os baselines se eles já estiverem registrados no arquivo de experimentos.
`make all` executa primeiro a preparação dos dados brutos e depois o treinamento.
A base processada publicada pode ser obtida como descrito em
[execução dos baselines](docs/docker-t13.md).

## Resultados

Na comparação registrada em [reports/tables/comparacao_modelos.md](reports/tables/comparacao_modelos.md), o Gradient Boosting foi escolhido pela validação e obteve PR-AUC de 0,227 no teste; o baseline de persistência obteve 0,149. Os resultados completos, incluindo intervalos e análise estatística exploratória, estão em [docs/avaliacao-t15.md](docs/avaliacao-t15.md).

## Limitações

O estudo se restringe a Petrolina e Juazeiro; não se propõe a generalizar para outros biomas nem a identificar infratores ou fiscalizar em tempo real. Entre os riscos estão o desbalanceamento, a qualidade dos dados, o vazamento de informações e a dependência espacial e temporal. O modelo não deve ser usado como evidência de infração ambiental.

## Integrantes

- Rodrigo Otavio Bertipalha de Paula Martins
- Pamela Cardoso Araujo
- Lucas Henrique Cipriano Lima
- Sebastião Araujo Rodrigues

## Licença

Este projeto está disponível sob a licença MIT; consulte [LICENSE](LICENSE).
