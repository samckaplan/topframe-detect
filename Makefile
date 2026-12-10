.PHONY: test bench serve app check install clean

test:
	python3 -m unittest discover -s tests -v

bench:
	python3 -m topframe_detect bench --repeat 6

serve:
	python3 -m topframe_detect serve --port 8766

app:
	./packaging/macos/install-app.sh

check: test bench

install:
	python3 -m pip install --user .

clean:
	rm -rf build dist *.egg-info
	find . -name '__pycache__' -type d -prune -exec rm -rf {} +