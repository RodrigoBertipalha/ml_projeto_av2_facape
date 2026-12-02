# Metodologia

A unidade de análise é a célula-ano. A base reúne 11.278 células observadas de 2017 a 2025, agrupadas em 143 blocos espaciais de 10 km, e o alvo é binário: indica se houve desmatamento na célula naquele ano. Como o desmatamento é um evento raro (cerca de 5,6% das células-ano no treino e 7,85% no teste), a métrica primária adotada foi a área sob a curva Precision-Recall (PR-AUC, calculada como precisão média), que não é inflada pela abundância da classe negativa, diferentemente da acurácia e da AUC-ROC. Complementarmente, foram registradas precisão, revocação e F1.

## Divisão entre treino e teste

A divisão entre treino e teste foi temporal, e não aleatória. Os anos de 2017 a 2022 formam o conjunto de treino (67.668 observações) e os anos de 2023 a 2025 formam o conjunto de teste (33.834 observações). Esse desenho reproduz o uso pretendido do modelo, que prevê o futuro a partir do passado, e impede que informação posterior ao período de treino influencie o ajuste. O conjunto de teste não participou de nenhuma decisão de modelagem: foi usado somente na avaliação final, uma única vez para cada modelo candidato em cada execução do procedimento.

## Pipeline de preparação dos dados

A preparação dos dados foi implementada como um pipeline que encadeia o pré-processamento e o modelo. Todos os atributos utilizados são numéricos e passam por imputação de valores ausentes pela mediana, seguida de padronização (média zero e desvio-padrão unitário). Esse pré-processamento é ajustado exclusivamente com os dados de treino de cada etapa: dentro da validação cruzada, é reajustado a cada partição, de modo que nem a partição de validação nem o conjunto de teste influenciam as estatísticas de imputação e de escala. Isso evita o vazamento de informação entre treino e avaliação.

## Baselines

Antes de qualquer modelo, foram estabelecidos dois baselines triviais, avaliados no conjunto de teste. O primeiro é a persistência, que prevê desmatamento no ano t quando a célula desmatou no ano t−1; células sem observação anterior recebem a previsão de não desmatamento. O segundo é a classe majoritária, que atribui sempre a classe mais frequente no treino. Esses baselines definem o patamar mínimo que os modelos precisam superar, sendo a persistência o mais exigente, já que o desmatamento do ano anterior é uma informação disponível e fortemente associada ao evento.

## Modelos

Foram comparados três modelos de famílias distintas, escolhidos por representarem estratégias de aprendizado diferentes e amplamente utilizadas em dados tabulares. A regressão logística é um modelo linear e interpretável, cujos coeficientes permitem avaliar o efeito de cada atributo, e serve de referência de simplicidade. A Random Forest combina muitas árvores de decisão treinadas em amostras diferentes (bagging), o que lhe permite capturar relações não lineares e interações entre atributos com boa robustez a ruído. O Gradient Boosting constrói árvores de forma sequencial, cada uma corrigindo os erros das anteriores (boosting), e costuma alcançar alto desempenho em dados tabulares; foi utilizada a implementação baseada em histogramas.

Além disso, cada modelo foi treinado em duas versões, com e sem a variável de distância à via principal, derivada do OpenStreetMap, para medir a contribuição dessa variável por meio da diferença de PR-AUC. Como a malha viária utilizada data de janeiro de 2020, os anos mais antigos do treino podem conter informação posterior à malha, o que torna o teste, posterior a ela, a comparação mais limpa.

## Ajuste de hiperparâmetros

Os hiperparâmetros foram ajustados por busca exaustiva em grade, conduzida exclusivamente dentro da validação cruzada do conjunto de treino. Para a regressão logística, variou-se o parâmetro de regularização C; para a Random Forest, a profundidade máxima das árvores e o número mínimo de observações por folha, com 200 árvores; e, para o Gradient Boosting, a taxa de aprendizado e a profundidade máxima, com 200 iterações e sem parada antecipada. Cada combinação foi avaliada em todas as partições, e foi escolhida aquela com maior PR-AUC média de validação. A busca foi realizada separadamente para cada modelo e para cada versão do conjunto de atributos.

## Validação cruzada

A validação cruzada utilizou partições agrupadas por bloco espacial, com cinco partições repetidas três vezes, totalizando quinze avaliações por combinação de hiperparâmetros. O agrupamento por bloco garante que células vizinhas, que compartilham condições semelhantes de risco, não apareçam simultaneamente no treino e na validação, o que superestimaria o desempenho por autocorrelação espacial. A cada repetição, os blocos são redistribuídos entre as partições com uma semente diferente, e as mesmas partições são usadas para todos os modelos e combinações, o que permite comparações pareadas. Partições de validação sem nenhum caso positivo, nas quais a PR-AUC não é definida, são excluídas do cálculo da média.

## Tratamento do desbalanceamento

O desbalanceamento foi tratado em três frentes. Primeiro, os três modelos foram treinados com ponderação inversamente proporcional à frequência das classes, de modo que erros na classe rara pesam mais no ajuste. Segundo, adotou-se a PR-AUC como métrica de seleção, por refletir o desempenho na classe de interesse. Terceiro, a regra de decisão não utilizou o limiar convencional de 0,5: o limiar de decisão foi escolhido sobre a curva Precision-Recall, no ponto que maximiza o F1, calculado a partir das predições fora da amostra da validação cruzada do treino. Não foram aplicadas técnicas de reamostragem, e a prevalência original foi preservada nos conjuntos de treino e de teste, para que a avaliação reflita a frequência real do fenômeno.

## Escolha do modelo campeão

O modelo campeão foi definido como aquele com maior PR-AUC média de validação entre todas as configurações avaliadas, isto é, as três famílias nas duas versões do conjunto de atributos, sem consulta ao conjunto de teste. O limiar de decisão foi então obtido para o campeão, conforme descrito, e o desempenho final foi aferido no conjunto de teste, com PR-AUC, precisão, revocação e F1 no limiar escolhido, comparados aos baselines. Todos os experimentos, incluindo cada partição, os hiperparâmetros testados, o limiar e os resultados de teste, foram registrados com data e identificador de versão do código, o que assegura a rastreabilidade e a reprodutibilidade.