# Comparação estatística dos modelos (T15)

Na raiz do repositório, com as dependências instaladas e a base processada disponível:

```bash
python src/evaluation/testes_estatisticos.py
```

O comando gera os CSVs `t15_*.csv` em `reports/tables/` e o gráfico
`reports/figures/fig09_ap_t15.png`. As opções ficam em
[`configs/base.yaml`](../configs/base.yaml). A seção `evaluation` define
o número de reamostragens (`bootstrap_reps`), quantos folds rodam em
paralelo (`jobs`) e a pasta de saída (`report_dir`). Para uma execução
de verificação, use outra pasta de saída para preservar os relatórios
do artigo. O caminho do parquet é definido em `data.path`.

A comparação usa os três pipelines e as grades de hiperparâmetros da T14,
sem a distância às vias do OSM, além do baseline de persistência (`alvo_t1`).
Os exemplos de 2023–2025 ficam reservados ao teste temporal da T14.
A validação usa automaticamente os dois anos mais recentes disponíveis
no período de treino configurado. No recorte atual, são 2021 e 2022.
Com 5 folds espaciais e 3 repetições, são 30 avaliações pareadas.
Cada treino externo usa anos anteriores ao validado e exclui os blocos
avaliados.
Blocos adjacentes podem ficar em conjuntos diferentes, pois não há uma
faixa de separação entre treino e validação.

Dentro de cada treino externo, o ano mais recente serve de validação para
a busca de hiperparâmetros em 3 folds espaciais. Cada ajuste interno usa
anos anteriores e exclui os blocos de sua validação. Selecionamos os
hiperparâmetros pela maior AP média interna e escolhemos o limiar que
maximiza F1 na curva precisão–revocação das previsões internas fora da
amostra. O modelo é então reajustado em todo o treino externo. A tabela
de limiares registra os parâmetros, o limiar e a precisão e revocação
observadas na validação externa. Cada limiar pertence ao seu ajuste.

O resumo informa a média e o desvio-padrão das APs por fold e a AP global
média com IC 95% por bootstrap espacial, conforme a T8. O gráfico usa
a AP global, que é a quantidade para a qual esse intervalo é calculado.
Friedman testa a hipótese de igualdade dos ranks de desempenho sob o
modelo nulo. Nemenyi ajusta os valores de *p* das seis comparações por
pares. O delta de Cliff compara a distribuição dos desempenhos por fold
e seu sinal indica a direção do efeito para o primeiro modelo do par.

Os folds e os anos reutilizam observações de treinamento. Os valores de
*p* têm interpretação exploratória e o bootstrap não reajusta os
modelos nem estima a incerteza sobre novos anos. A avaliação reproduz a
ordem dos anos disponíveis no parquet. Uma previsão operacional também
dependeria das datas reais de publicação dos atributos defasados.

## Resultados para a T18

Em 30 avaliações com separação por ano e bloco espacial, a Random Forest
teve a maior AP média por fold (0,199 ± 0,058), seguida de Gradient
Boosting (0,189 ± 0,053), regressão logística (0,159 ± 0,047) e persistência
(0,133 ± 0,046). A AP global média da Random Forest foi 0,172
(IC 95% de 0,148 a 0,199), frente a 0,135 (0,113 a 0,157) para a
persistência. O [gráfico](../reports/figures/fig09_ap_t15.png) e a
[tabela de resumo](../reports/tables/t15_resumo_modelos.csv) mostram o
resultado dos quatro modelos.

Com nível de referência de 5%, Friedman rejeitou nominalmente a hipótese
nula de igualdade dos ranks (χ²(3) = 69,72, *p* = 4,90 × 10⁻¹⁵). Pelo
pós-teste de Nemenyi, todos os modelos treinados superaram a persistência
na análise exploratória (maior *p* ajustado = 0,0195). Para Random Forest
em relação à persistência, o delta de Cliff foi +0,627. A análise não
detectou diferença entre Random Forest e Gradient Boosting (*p* ajustado
= 0,805, delta de Cliff = +0,080 para a Random Forest). A
[tabela de comparações](../reports/tables/t15_comparacoes.csv) traz todos
os pares. A dependência entre folds e anos limita a interpretação desses
valores de *p*.

Os resultados da validação sugerem que os modelos treinados ordenam as
células por risco de desmatamento melhor que o baseline de persistência.
A Random Forest obteve a maior AP média por fold, mas a comparação
exploratória não detectou diferença em relação ao Gradient Boosting.
Esses resultados, por si só, não sustentam uma troca do modelo selecionado
na T14.

A distinção entre os protocolos deve aparecer no artigo. Esta comparação
usa validação em 2021–2022 com treino em anos anteriores e sem OSM. A T14
selecionou o campeão com validação espacial e reportou o teste temporal
de 2023–2025 separadamente.

Para referência, as medianas entre folds (limiar, precisão, revocação)
foram (0,574, 0,197, 0,386) para Random Forest e (0,581, 0,193, 0,339)
para Gradient Boosting. São três medianas marginais de ajustes distintos.
Os [limiares por fold](../reports/tables/t15_limiares.csv) são pontuações de
risco e não foram calibrados como probabilidades.
