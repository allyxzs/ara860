.PHONY: test demo grafico serve assets check clean

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara860 demo

grafico:
	./bin/ara860 grafico assets/grafico.svg

serve:
	./bin/ara860 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara860 demo
	./bin/ara860 rotulo exemplo/produto.json
	./bin/ara860 grafico $${TMPDIR:-/tmp}/grafico-860.svg
	diff assets/grafico.svg $${TMPDIR:-/tmp}/grafico-860.svg

clean:
	find . -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true
