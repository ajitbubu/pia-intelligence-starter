.PHONY: test demo run
test:
	python -m unittest discover -s tests -v
demo:
	python -m scripts.demo
run:
	python -m scripts.run_local
