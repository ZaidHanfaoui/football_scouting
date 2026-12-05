.PHONY: install run test lint radar clean

install:
	pip install -e ".[dev]"

run:
	python -m fsp.pipeline

test:
	pytest -q

lint:
	ruff check src tests

radar:
	python -m fsp.viz --player-id P0001

clean:
	rm -rf data/processed/*.csv .pytest_cache .ruff_cache
