# Sponge Project (analytics_core)

A configuration-driven data profiling and cleaning pipeline for freshwater sponge ecology and water-chemistry datasets.

> **Data privacy notice**
> Raw and processed datasets (`data/`), runtime logs (`logs/`), and visualization scripts and figures (`plot/`, `reports/`) are excluded from version control and kept locally only.

## 1. Key capabilities

**Config-driven pipeline** (`config/cleaning.yaml`)
Centralizes file paths, missing-value tokens, species and water-chemistry column groups, geographic bounds, date formats, typo corrections, and water-quality level bins.

**Data profiling** (`notebooks/01_profile.py`)
Inspects dataset dimensions, data types, missing rates (flagging columns above 70%), summary statistics, primary-key uniqueness (Site + Date), and coordinate format and outliers.

**Data cleaning** (`src/core_analytics/cleaner.py`)

- Normalizes column names (strips whitespace, lowercases) and drops fully empty or duplicate columns
- Converts blank and placeholder strings (`na`, `N/A`, `-`, `tbd`, etc.) to missing values
- Encodes 17 sponge species columns as presence/absence (1/0)
- Sets out-of-bounds coordinates to missing (Lat 24.0 to 37.0, Long -100.0 to -79.0) and logs them with Excel row numbers
- Fixes known month typos and parses multiple date formats
- Cleans 22 water-chemistry and ion parameters
- Adds level columns for pH, conductivity, DO, nitrate, and calcium, each next to its source column

**Logging and timing**
Row-level warnings are written through `core_analytics.utils.logger`, and key steps are timed with `core_analytics.utils.timer`.

## 2. Project structure

```
sponge_proj/
├── apps/                       # Application entry points (reserved)
├── config/
│   └── cleaning.yaml           # Cleaning rules, bounds, and thresholds
├── data/                       # [Local only]
│   ├── 01_raw/                 # Raw Excel datasets (never modified)
│   └── 02_processed/           # Cleaned output (Holistic_final.xlsx)
├── logs/                       # [Local only]
│   ├── 01_profile.log          # Profiling output
│   └── 02_clean.log            # Cleaning warnings
├── notebooks/
│   └── 01_profile.py           # Exploratory profiling script
├── plot/                       # [Local only] Visualization scripts
├── reports/                    # [Local only] Figures and reports
├── src/
│   └── core_analytics/         # Importable package (dist: analytics_core)
│       ├── utils/              # Logger and timer
│       ├── __init__.py
│       ├── cleaner.py          # Data cleaning pipeline
│       └── config.py           # Path resolution and YAML loader
├── .gitignore
├── debugging_notes.md          # Development and troubleshooting log
└── pyproject.toml              # Build config, dependencies, and tool settings
```

## 3. Setup

Requires Python 3.10 or later.

```bash
git clone https://github.com/fengye-build/sponge_proj.git
cd sponge_proj

python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate

pip install -e .               # runtime dependencies
pip install -e ".[dev]"        # plus development tools
```

## 4. Usage

Place the raw dataset at `data/01_raw/Holistic Data Set.xlsx`, or change `source.path` in `config/cleaning.yaml`.

```bash
python -m core_analytics.config     # check directories and config
python notebooks/01_profile.py      # profile the data (logs/01_profile.log)
python -m core_analytics.cleaner    # clean the data (data/02_processed/)
```

## 5. Code quality

Lint with Ruff (line length 88):

```bash
ruff check .
```