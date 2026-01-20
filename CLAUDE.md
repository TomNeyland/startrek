# startrek

Python CLI for downloading and extracting structured data from Star Trek transcripts.

## Code Organization Principles

**Split early, split often.** When adding new functionality:
- Create subpackages (directories with `__init__.py`) not monolithic files
- Each extractor type gets its own file in `extractors/`
- Each rollup type gets its own file in `rollups/`
- CLI commands grouped by domain in `cli/`
- Roll things up via `__init__.py` exports

Avoid 500+ line files. If a file is getting long, split it.

## Structure

```
startrek/
├── startrek/
│   ├── __init__.py
│   ├── llm.py              # LiteLLM wrapper
│   ├── crawler.py          # Transcript fetching
│   ├── cli/                # CLI commands
│   │   ├── __init__.py     # Main CLI group + registration
│   │   ├── download.py     # Download commands
│   │   ├── extract.py      # Extract commands
│   │   └── rollup.py       # Rollup commands
│   ├── extractors/         # Extraction types
│   │   ├── __init__.py     # Common extraction logic
│   │   ├── violence.py     # Janeway/Kirk violence
│   │   └── creatures.py    # Animals/monsters
│   ├── rollups/            # Rollup logic
│   │   ├── __init__.py
│   │   ├── violence.py
│   │   └── creatures.py
│   └── models/             # Pydantic schemas
│       ├── __init__.py
│       ├── violence.py
│       └── creatures.py
├── workspace/
│   ├── transcripts/{series}/
│   ├── extractions/{type}/{series}/
│   └── rollups/{type}.json
└── pyproject.toml
```

## CLI

```bash
# Download
startrek download voyager
startrek download --all

# Extract (--limit for testing)
startrek extract janeway-violence --limit 10
startrek extract creatures --series voyager --limit 5
startrek extract creatures --series all

# Rollup
startrek rollup creatures
startrek rollup janeway-violence
```

## Adding a New Extractor

1. Create model in `models/{name}.py`
2. Create extractor in `extractors/{name}.py` with prompt + model ref
3. Create rollup in `rollups/{name}.py`
4. Add CLI commands in `cli/extract.py` and `cli/rollup.py`
5. Export in `__init__.py` files

## Transcript Source

https://www.chakoteya.net/
