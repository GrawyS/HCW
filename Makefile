PYTHON ?= python3

.PHONY: test check demo

test:
	PYTHONPATH=src $(PYTHON) -m unittest discover -s tests -v

check:
	$(PYTHON) tools/check_style.py src tests tools

demo:
	mkdir -p out
	for name in basic server study_plan; do \
	    ./run.sh -o out/$$name.json < examples/$$name.cfg; \
	done
	cat out/*.json
