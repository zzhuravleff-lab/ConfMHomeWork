PYTHON ?= python3

.PHONY: run test clean

run:
	$(PYTHON) -m src.cli -i examples/sample.cfg

test:
	$(PYTHON) -m unittest discover -s tests -v

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	rm -rf build dist *.egg-info