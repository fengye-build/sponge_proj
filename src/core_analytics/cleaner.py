"""
CLEAN DATA MODULE
1. name of column  -> drop two side blank and convert to lower case
2. "lat" & "long" columns: check the range, and convert to varchar to clean the blank;
3. "sponge species" columns: drop the blank and all convert to 1/0 demonstrate existance or not
4. water_chemistry columns: drop the messy value, do not consider fillna
5. delete all duplicate columns, and log warning the columns missing rate> 70%
6. generate the time format
7. correct some "word spelling error"
8. delete 100% empty columns (water test & species)
9. convert site/visit/movement to string type


"""
"""Clean the raw data file and save the processed result."""

import numpy as np
import pandas as pd

from core_analytics.utils.logger import setup_logger
from core_analytics.utils.timer import timer
from core_analytics.config import PROJECT_ROOT, LOGS_DIR, load_config, verify_proj_structure
logger = setup_logger(log_dir=LOGS_DIR, log_file="02_clean.log")


def _norm(name) -> str:
    return str(name).strip().lower()


def _log_bad_rows(df: pd.DataFrame, mask: pd.Series, col: str, reason: str) -> None:
    for idx in df.index[mask]:
        logger.warning(
            f"[{col}] {reason}: excel_row={idx + 2}, site={df.at[idx, 'site']}, "
            f"value={df.at[idx, col]!r}"
        )


def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    df.columns = df.columns.map(_norm)
    return df


def clean_blanks(df: pd.DataFrame, na_values: list) -> pd.DataFrame:
    df = df.replace(r"^\s+|\s+$", "", regex=True)
    return df.replace([*na_values, ""], np.nan)


def drop_empty_and_duplicate_columns(df: pd.DataFrame) -> pd.DataFrame:
    empty = df.columns[df.isna().all()].tolist()
    if empty:
        df = df.drop(columns=empty)
        logger.warning(f"Dropped empty columns: {empty}")

    dup_name = df.columns.duplicated()
    if dup_name.any():
        logger.warning(f"Dropped duplicate column names: {df.columns[dup_name].tolist()}")
        df = df.loc[:, ~dup_name]

    dup_value = df.T.duplicated()
    if dup_value.any():
        logger.warning(f"Dropped duplicate-content columns: {df.columns[dup_value].tolist()}")
        df = df.loc[:, ~dup_value]
    return df.copy()


def warn_high_missing(df: pd.DataFrame, threshold: float) -> pd.DataFrame:
    rate = df.isna().mean()
    high = rate[rate > threshold].sort_values(ascending=False)
    if not high.empty:
        detail = ", ".join(f"{c}={v:.1%}" for c, v in high.items())
        logger.warning(f"Columns with missing rate > {threshold:.0%}: {detail}")
    return df


def clean_id_columns(df: pd.DataFrame, cols: list) -> pd.DataFrame:
    for col in [c for c in cols if c in df.columns]:
        df[col] = df[col].map(str, na_action="ignore").astype("string")
    return df


def clean_coordinates(df: pd.DataFrame, bounds: dict) -> pd.DataFrame:
    for col, (low, high) in bounds.items():
        num = pd.to_numeric(df[col], errors="coerce")
        bad = df[col].notna() & ~num.between(low, high)
        _log_bad_rows(df, bad, col, "invalid coordinate -> NA")
        df[col] = num.mask(bad).map("{:.6f}".format, na_action="ignore").astype("string")
    return df


def clean_species(df: pd.DataFrame, cols: list) -> pd.DataFrame:
    for col in [c for c in cols if c in df.columns]:
        num = pd.to_numeric(df[col], errors="coerce")
        _log_bad_rows(df, df[col].notna() & (num.isna() | (num < 0)), col, "messy value -> 0")
        df[col] = (num > 0).astype("Int8")
    return df


def clean_water_chemistry(df: pd.DataFrame, cols: list) -> pd.DataFrame:
    for col in [c for c in cols if c in df.columns]:
        num = pd.to_numeric(df[col], errors="coerce")
        bad = df[col].notna() & (num.isna() | (num < 0))
        if col == "ph":
            bad |= num > 14
        _log_bad_rows(df, bad, col, "messy value -> NA")
        df[col] = num.mask(bad)
    return df


def clean_date(df: pd.DataFrame, formats: list, typos: dict) -> pd.DataFrame:
    text = df["date"].astype("string")
    for wrong, right in typos.items():
        text = text.str.replace(wrong, right, regex=False)

    parsed = pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns]")
    for fmt in formats:
        result = pd.to_datetime(text, format=fmt, errors="coerce", utc=True)
        parsed = parsed.fillna(result.dt.tz_localize(None))

    _log_bad_rows(df, df["date"].notna() & parsed.isna(), "date", "unparseable date -> NaT")
    df["date"] = parsed
    return df


def handle_regular_missing(df: pd.DataFrame, cols: list, drop: bool = False) -> pd.DataFrame:
    mask = df[cols].isna().any(axis=1)
    logger.warning(
        f"{int(mask.sum())} rows have missing values in regular cols "
        f"({'dropped' if drop else 'kept'})"
    )
    return df.loc[~mask].copy() if drop else df


def load_raw_file(source: dict) -> pd.DataFrame:
    path = PROJECT_ROOT / source["path"]
    if not path.exists():
        raise FileNotFoundError(f"failed to find the raw data file: {path}")
    return pd.read_excel(path, sheet_name=source.get("sheet_name", 0), engine="openpyxl")


def clean_data(raw_df: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    species = [_norm(c) for c in cfg["species_cols"]]
    water = [_norm(c) for c in cfg["water_chem_cols"]]
    regular = [_norm(c) for c in cfg["regular-cols"]]
    bounds = {_norm(k): v for k, v in cfg["geo_bounds"].items()}
    id_cols = [c for c in regular if c not in {*bounds, "date", "# of sponges"}]

    missing = set(species + water + regular) - {_norm(c) for c in raw_df.columns}
    if missing:
        raise KeyError(f"columns in yaml but not in data: {sorted(missing)}")

    return (
        raw_df.copy()
        .pipe(clean_column_names)
        .pipe(clean_blanks, na_values=cfg["na_values"])
        .pipe(drop_empty_and_duplicate_columns)
        .pipe(clean_id_columns, cols=id_cols)
        .pipe(clean_coordinates, bounds=bounds)
        .pipe(clean_species, cols=species)
        .pipe(clean_water_chemistry, cols=water)
        .pipe(clean_date, formats=cfg["time_formats"], typos=cfg["date_typos"])
        .pipe(handle_regular_missing, cols=regular, drop=cfg.get("drop_missing_rows", False))
        .pipe(warn_high_missing, threshold=cfg["high_missing_threshold"])
        .rename(columns={"# of sponges": "number_of_sponges"})   
        .pipe(add_level_columns, levels=cfg["levels"])           
    )
# according to the definition of range; increase some columns
def add_level_columns(df: pd.DataFrame, levels: dict) -> pd.DataFrame:
    """Add category columns (ph_level, cond_level ...) from yaml edges; NA stays NA"""
    for name, rule in levels.items():
        bins = [-np.inf, *rule["edges"], np.inf]
        values = pd.cut(df[rule["source"]], bins=bins, labels=rule["labels"], right=False)
        position = df.columns.get_loc(rule["source"]) + 1
        df.insert(position, name, values)
    return df

def main() -> None:
    verify_proj_structure()
    cfg = load_config()
    output_file = PROJECT_ROOT / cfg["output"]["process_path"]
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with timer("READ RAW DATA"):
        raw_df = load_raw_file(cfg["source"])
    with timer("CLEAN DATA"):
        df = clean_data(raw_df, cfg)
    df.to_excel(output_file, index=False, engine="openpyxl")
    logger.info(f"Saved {df.shape[0]} rows x {df.shape[1]} cols -> {output_file}")


if __name__ == "__main__":
    main()