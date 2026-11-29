# ohtuvarasto
[![GHA workflow badge](https://github.com/beckynguyentmk/ohtuvarasto/actions/workflows/main.yml/badge.svg)](https://github.com/beckynguyentmk/ohtuvarasto/actions)

[![codecov](https://codecov.io/github/beckynguyentmk/ohtuvarasto/graph/badge.svg?token=HVKUOSTXMH)](https://codecov.io/github/beckynguyentmk/ohtuvarasto)

## Running the warehouse app

Install the project dependencies with `uv sync`, then start the web app from
the `src` directory:

```sh
cd src
uv run flask --app app:application run
```

Open the address printed by Flask (usually http://127.0.0.1:5000). Use the
forms to create warehouses and add or remove products. Run the tests from the
repository root with `uv run pytest`.
