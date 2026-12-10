PYTHON ?= python3

.PHONY: test check demo

test:
	PYTHONPATH=src $(PYTHON) -m unittest discover -s tests -v

check:
	$(PYTHON) tools/check_style.py src tests tools

demo:
	mkdir -p out
	./run.sh -o out/basic.json < examples/basic.cfg
	cat out/basic.json
