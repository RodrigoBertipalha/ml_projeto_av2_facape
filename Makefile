PYTHON ?= python
TRAIN_ARGS ?=
export SEED ?= 42

.PHONY: data train all

# Prepara o recorte do projeto com os arquivos brutos descritos em docs/fontes-de-dados.md.
data:
	$(PYTHON) src/data/grade.py
	$(PYTHON) src/features/construir_base.py

# Treina e avalia os modelos com a base processada.
train:
	$(PYTHON) -m src.train $(TRAIN_ARGS)

all: data train
