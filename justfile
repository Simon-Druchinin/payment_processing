set dotenv-load

list:
  uv run just --list

lint:
	uv run prek --all-files

server:
	uv run python -m src
