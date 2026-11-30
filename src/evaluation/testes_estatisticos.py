"""Avaliação exploratória por blocos espaciais; execute com --help."""
import argparse
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import friedmanchisquare, rankdata, studentized_range
from sklearn.base import clone
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

FEATURES = ["focos_t1", "focos_5km_t1", "pct_veg_nativa_t2", "chuva_t1_mm",
            "desmat_acum_t1", "alvo_t1"]


def folds_espaciais(base, repeticoes=3, n_splits=5, seed=42):
    """Valida 2021–2025 em blocos não vistos e treina em anos anteriores."""
    grupos = base["bloco_espacial"].to_numpy()
    anos = base["ano"].to_numpy()
    anos_validacao = [ano for ano in sorted(np.unique(anos)) if 2021 <= ano <= 2025]
    if not anos_validacao or np.min(anos) >= min(anos_validacao):
        raise ValueError("São necessários anos de treino anteriores a 2021–2025.")
    for repeticao in range(repeticoes):
        divisor = GroupKFold(n_splits=n_splits, shuffle=True, random_state=seed + repeticao)
        for fold, (treino, teste) in enumerate(divisor.split(base, base["alvo"], grupos)):
            for ano in anos_validacao:
                yield repeticao, fold, ano, treino[anos[treino] < ano], teste[anos[teste] == ano]


def avaliar(base, modelos, folds):
    linhas, predicoes = [], []
    X, y = base[FEATURES], base["alvo"].to_numpy()
    for repeticao, fold, ano, treino, teste in folds:
        if np.unique(y[teste]).size < 2:
            raise ValueError(f"Fold {repeticao}/{fold} não contém as duas classes.")
        for nome, modelo in modelos.items():
            if modelo is None:
                scores = X.iloc[teste]["alvo_t1"].to_numpy()
            else:
                ajustado = clone(modelo).fit(X.iloc[treino], y[treino])
                scores = ajustado.predict_proba(X.iloc[teste])[:, 1]
            linhas.append({"repeticao": repeticao, "fold": fold, "ano": ano, "modelo": nome,
                           "average_precision": average_precision_score(y[teste], scores)})
            predicoes.append(pd.DataFrame({"repeticao": repeticao, "modelo": nome,
                "bloco_espacial": base.iloc[teste]["bloco_espacial"].to_numpy(),
                "alvo": y[teste], "pontuacao": scores}))
    return pd.DataFrame(linhas), pd.concat(predicoes, ignore_index=True)


def intervalo_blocos(predicoes, repeticoes_bootstrap=1000, seed=42):
    """Bootstrap de blocos nas previsões já obtidas, sem reajustar modelos."""
    rng = np.random.default_rng(seed)
    blocos = predicoes["bloco_espacial"].unique()
    amostras = rng.choice(blocos, size=(repeticoes_bootstrap, len(blocos)), replace=True)
    saida = []
    for nome, dados in predicoes.groupby("modelo", sort=False):
        ap_global = np.mean([
            average_precision_score(parte["alvo"], parte["pontuacao"])
            for _, parte in dados.groupby("repeticao", sort=False)
        ])
        estimativas = []
        for amostra in amostras:
            pesos = pd.Series(amostra).value_counts()
            valores = []
            for _, parte in dados.groupby("repeticao", sort=False):
                peso = parte["bloco_espacial"].map(pesos).fillna(0).to_numpy()
                if np.unique(parte.loc[peso > 0, "alvo"]).size < 2:
                    continue
                valores.append(average_precision_score(parte["alvo"], parte["pontuacao"], sample_weight=peso))
            if valores:
                estimativas.append(np.mean(valores))
        if len(estimativas) < repeticoes_bootstrap * 0.9:
            raise ValueError("Amostras bootstrap insuficientes com ambas as classes.")
        inferior, superior = np.percentile(estimativas, [2.5, 97.5])
        saida.append({"modelo": nome, "ap_global_media": ap_global,
                      "ic95_inferior": inferior, "ic95_superior": superior})
    return pd.DataFrame(saida)


def comparar(resultados):
    matriz = resultados.pivot(index=["repeticao", "fold", "ano"], columns="modelo", values="average_precision")
    if matriz.isna().any().any():
        raise ValueError("Resultados incompletos para os folds compartilhados.")
    pares = []
    ranks = np.apply_along_axis(rankdata, 1, -matriz.to_numpy())
    k, n = matriz.shape[1], matriz.shape[0]
    for i, j in combinations(range(k), 2):
        a, b = matriz.iloc[:, i].to_numpy(), matriz.iloc[:, j].to_numpy()
        diferencas = a[:, None] - b[None, :]
        delta = (np.count_nonzero(diferencas > 0) - np.count_nonzero(diferencas < 0)) / diferencas.size
        q = abs(ranks[:, i].mean() - ranks[:, j].mean()) / np.sqrt(k * (k + 1) / (6 * n))
        pares.append({"modelo_a": matriz.columns[i], "modelo_b": matriz.columns[j],
                      "delta_cliff": delta,
                      "p_nemenyi": studentized_range.sf(q * np.sqrt(2), k, np.inf) if k >= 3 else np.nan})
    if k >= 3:
        teste = friedmanchisquare(*(matriz[col] for col in matriz.columns))
        omnibus = pd.DataFrame([{"estatistica": teste.statistic, "p_valor": teste.pvalue}])
    else:
        omnibus = pd.DataFrame(columns=["estatistica", "p_valor"])
    return omnibus, pd.DataFrame(pares, columns=["modelo_a", "modelo_b", "delta_cliff", "p_nemenyi"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, default=Path("data/processed/base_celula_ano.parquet"))
    parser.add_argument("--saida", type=Path, default=Path("reports"))
    parser.add_argument("--modelos-exemplo", action="store_true", help="inclui três modelos ilustrativos")
    parser.add_argument("--bootstrap", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    if args.bootstrap < 100:
        parser.error("--bootstrap deve ser pelo menos 100")
    base = pd.read_parquet(args.base).reset_index(drop=True)
    obrigatorias = FEATURES + ["alvo", "bloco_espacial", "ano"]
    faltantes = set(obrigatorias) - set(base.columns)
    if faltantes:
        raise ValueError(f"Colunas ausentes: {sorted(faltantes)}")
    if base[["alvo", "alvo_t1", "bloco_espacial", "ano"]].isna().any().any():
        raise ValueError("Alvo, alvo_t1, bloco espacial e ano não podem conter valores ausentes.")
    if not set(base["alvo"].unique()) == {0, 1} or not set(base["alvo_t1"].unique()) <= {0, 1}:
        raise ValueError("Alvo e alvo_t1 devem ser binários, com ambas as classes no alvo.")
    modelos = {"persistencia": None}
    if args.modelos_exemplo:
        modelos.update({
            "regressao_logistica": make_pipeline(SimpleImputer(), StandardScaler(), LogisticRegression(max_iter=1000, random_state=args.seed)),
            "random_forest": make_pipeline(SimpleImputer(), RandomForestClassifier(n_estimators=100, random_state=args.seed, n_jobs=-1)),
            "gradient_boosting": HistGradientBoostingClassifier(random_state=args.seed),
        })
    resultados, predicoes = avaliar(base, modelos, folds_espaciais(base, seed=args.seed))
    resumo = resultados.groupby("modelo", as_index=False)["average_precision"].agg(media="mean", desvio_padrao="std")
    resumo = resumo.merge(intervalo_blocos(predicoes, args.bootstrap, args.seed), on="modelo")
    omnibus, pares = comparar(resultados)
    tabelas = args.saida / "tables"
    tabelas.mkdir(parents=True, exist_ok=True)
    for nome, tabela in [("resultados_folds", resultados), ("resumo_modelos", resumo), ("friedman", omnibus), ("comparacoes", pares)]:
        tabela.to_csv(tabelas / f"{nome}.csv", index=False)
    print(resumo.to_string(index=False))
    print("Comparações entre folds repetidos são exploratórias; consulte a documentação da T8.")


if __name__ == "__main__":
    main()
