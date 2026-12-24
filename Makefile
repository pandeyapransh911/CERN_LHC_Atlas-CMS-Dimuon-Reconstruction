.PHONY: setup test pipeline systematics
setup:
	python3 -m pip install --upgrade pip && pip install -e ".[dev]"
test:
	pytest -v
pipeline:
	python -m src.mass_reconstruction --config config/analysis_z_dimuon.json
systematics:
	python -m src.systematics --config config/analysis_z_dimuon.json
