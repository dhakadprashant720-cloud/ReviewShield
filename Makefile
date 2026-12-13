.PHONY: install run test lint train docker extension

install:
	pip install -r requirements-dev.txt

run:
	python -m app.app

test:
	pytest

lint:
	ruff check .

train:  ## needs data/raw/fake_reviews_dataset.csv
	python -m src.pipeline.training_pipeline

docker:
	docker compose up --build

extension:
	bash scripts/package_extension.sh
