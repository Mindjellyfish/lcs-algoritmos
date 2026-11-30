# Un único comando:  make
PY ?= python3

all: test bench plots

test:
	$(PY) test_lcs.py

bench:
	$(PY) bench.py

plots:
	$(PY) plots.py

.PHONY: all test bench plots
