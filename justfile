set dotenv-load

list:
  uv run just --list

lint:
	uv run prek --all-files
