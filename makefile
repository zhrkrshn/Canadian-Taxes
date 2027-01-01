run:
	python3 taxes.py

test:
	python3 -m unittest discover -s tests -t .

graph.png: graph.dot
	dot -Tpng graph.dot > graph.png

.PHONY: run test
