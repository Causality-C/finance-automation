## Finance Automation

Cheeky Python CLI (Typer + pandas) that normalizes downloaded credit card statement CSVs (Amex, Chase, Capital One) into a single consistent schema and optionally merges them into one CSV.

### Features
- **Normalize statements**: Supports `amex`, `chase`, and `c1` (Capital One) CSV formats
- **Unified schema**: Outputs `date`, `expense`, `amount`, `bank`
- **Merge multiple files**: Combine across banks with optional `--sort` and `--output`
- **Fast CLI**: Built with Typer; runs nicely with `uv`

### Requirements
- **Python**: >= 3.11
- **uv** (recommended) or **pip**

### Install
- **With uv (recommended)**

  ```bash
  # One-off run (creates a venv automatically)
  uv run data-tool --help

  # Or set up a project venv and install locally
  uv venv
  source .venv/bin/activate
  uv pip install -e .
  ```

- **With pip**

  ```bash
  python -m venv .venv
  source .venv/bin/activate
  pip install -e .
  ```

### Usage
The CLI entrypoint is `data-tool`. Use `--help` on any command for details.

```bash
data-tool --help
```

#### Process a single statement
- **Amex**
  ```bash
  data-tool amex --path path/to/amex.csv
  ```
- **Capital One (c1)**
  ```bash
  data-tool c1 --path path/to/c1.csv
  ```
- **Chase**
  ```bash
  data-tool chase --path path/to/chase.csv --output output/chase_processed.csv
  ```
  If `--output` is a directory, a timestamped filename is created.

#### Merge multiple statements
You can pass each option multiple times to include many files.

```bash
data-tool merge \
  --amex data/amex_oct.csv --amex data/amex_sep.csv \
  --c1 data/c1_oct.csv \
  --chase data/chase_oct.csv \
  --sort \
  --output output/merged.csv
```

If `--output` points to a directory, the merged CSV is saved as `merged_YYYY-MM-DD_HH-MM-SS.csv`.

### CSV assumptions per bank
- **Amex**
  - Drops rows whose `Description` contains "autopay"
  - Column mapping: `Date` → `date`, `Description` → `expense`, `Amount` → `amount`
- **Capital One (c1)**
  - Drops rows whose `Description` contains "automatic payment"
  - Parses `Debit`/`Credit` to numeric; blanks/NaN treated as `0.0`
  - Computes `Amount` as `Debit - Credit`
  - Formats `TransactionDate` to `MM/DD/YYYY` and maps to `date`
- **Chase**
  - Drops rows whose `Description` contains "automatic payment"
  - Flips sign: `Amount = Amount * -1`
  - Column mapping: `TransactionDate` → `date`, `Description` → `expense`, `Amount` → `amount`

### Output schema
All pipelines normalize to the same columns:

```text
date, expense, amount, bank
```

- **date**: `MM/DD/YYYY` string
- **expense**: original merchant/description
- **amount**: float; positive for debits (spend), negative for credits/refunds
- **bank**: one of `amex`, `chase`, `c1`

### Examples
- Inspect normalized head for a single file:
  ```bash
  uv run data-tool amex --path data/11_8_25/amex_gold.csv
  ```
- Merge across banks and save (sorted by date):
  ```bash
  uv run data-tool merge \
    --amex data/11_8_25/amex_gold.csv \
    --c1 data/11_8_25/c1_vx.csv \
    --chase data/11_8_25/chase_amazon.csv \
    --sort \
    --output output/
  ```

### Development
```bash
# Setup
uv venv && source .venv/bin/activate
uv pip install -e ".[dev]"

# Lint / format (ruff)
uv run ruff check .
uv run ruff format .
```

### Notes
- The `amex` and `c1` commands print a preview (first 5 rows). To save files for those, use the `merge` command with a single input and `--output`.
- No de-duplication is performed; provide already de-duplicated inputs or post-process as needed.