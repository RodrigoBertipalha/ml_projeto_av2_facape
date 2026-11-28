# Licença dos dados

A licença MIT do repositório (`LICENSE`) cobre **apenas o código**. Os dados
seguem as licenças abaixo.

## Base `base_celula_ano.parquet`

A base célula × ano (`data/processed/base_celula_ano.parquet`, publicada na
release `base-v1.0`) é distribuída sob a licença
**[Creative Commons Atribuição-CompartilhaIgual 4.0 Internacional (CC BY-SA 4.0)](https://creativecommons.org/licenses/by-sa/4.0/deed.pt-br)**.
Essa licença vem do PRODES Caatinga, que é CC BY-SA 4.0 e dá origem ao alvo e
ao histórico de desmatamento.

Quem redistribuir a base, ou uma obra derivada dela, deve:
- **creditar** as fontes listadas abaixo;
- **indicar** se fez alterações;
- **distribuir** o resultado sob a mesma licença.

### Coluna `dist_via_principal_km`: OpenStreetMap, ODbL 1.0

A coluna `dist_via_principal_km` deriva do OpenStreetMap (extrato Geofabrik de
1º/jan/2020). Por isso está sujeita à
**[Open Database License 1.0 (ODbL)](https://opendatacommons.org/licenses/odbl/1-0/)**:

> © OpenStreetMap contributors — https://www.openstreetmap.org/copyright

Quem redistribuir essa coluna, ou uma base derivada dela, deve manter a
atribuição acima e oferecer a base derivada sob a ODbL.

## Créditos das fontes

| Fonte | Uso na base | Licença | Crédito |
|---|---|---|---|
| PRODES Caatinga (INPE/TerraBrasilis) | `alvo`, `alvo_t1`, `desmat_acum_t1` | CC BY-SA 4.0 | Instituto Nacional de Pesquisas Espaciais (INPE), Programa BiomasBR/PRODES |
| MapBiomas Coleção 10 | `pct_veg_nativa_t2` | CC BY 4.0 | Projeto MapBiomas; Souza et al. (2020), *Remote Sensing* 12(17), https://doi.org/10.3390/rs12172735 |
| CHIRPS v2.0 (Climate Hazards Center/UCSB) | `chuva_t1_mm` | Domínio público (CC0) | Funk et al. (2015), *Scientific Data* 2, 150066, https://doi.org/10.1038/sdata.2015.66 |
| Programa Queimadas (INPE/BDQueimadas) | `focos_t1`, `focos_5km_t1` | Dados abertos do INPE | Instituto Nacional de Pesquisas Espaciais (INPE), Programa Queimadas |
| OpenStreetMap (Geofabrik) | `dist_via_principal_km` | ODbL 1.0 | © OpenStreetMap contributors |
| Malha Municipal 2022 (IBGE, via geobr) | grade, `code_muni`, `municipio`, `uf` | Dados públicos do IBGE | Instituto Brasileiro de Geografia e Estatística (IBGE) |

URLs, datas de acesso e SHA-256 de cada arquivo bruto estão em
[fontes-de-dados.md](fontes-de-dados.md).

## Uso

A base indica **incremento de desmatamento mapeado pelo PRODES**. Ela não
avalia a legalidade da supressão: o próprio INPE apenas quantifica e
espacializa as ocorrências. A base e os modelos treinados com ela **não
devem ser usados como evidência de infração ambiental** (ver
[proposta](proposta.md)).
