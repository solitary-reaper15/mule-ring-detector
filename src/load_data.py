"""Read IBM AMLworld transfers into pandas."""

import csv
from pathlib import Path

import pandas as pd


DEFAULT_FILE = Path(__file__).resolve().parents[1] / "data/raw/HI-Small_Trans.csv"
# IBM uses "Account" twice: the sender comes first, then the receiver.
COLUMNS = (
    ("Timestamp", "timestamp"),
    ("From Bank", "sender_bank"),
    ("Account", "sender_account"),
    ("To Bank", "receiver_bank"),
    ("Account", "receiver_account"),
    ("Amount Received", "amount_received"),
    ("Receiving Currency", "receiving_currency"),
    ("Amount Paid", "amount_paid"),
    ("Payment Currency", "payment_currency"),
    ("Payment Format", "payment_format"),
    ("Is Laundering", "is_laundering"),
)


def load_data(path: str | Path = DEFAULT_FILE) -> pd.DataFrame:
    """Return one row per transfer, numbered in the original file order."""
    path = Path(path)
    with path.open(encoding="utf-8-sig", newline="") as source:
        if next(csv.reader(source), None) != [raw for raw, _ in COLUMNS]:
            raise ValueError(f"{path.name}: unexpected IBM transaction CSV header")

    df = pd.read_csv(
        path,
        header=0,
        names=[name for _, name in COLUMNS],
        dtype="string",
        encoding="utf-8-sig",
        keep_default_na=False,
        na_values=[""],
    )
    # pandas can treat extra leading fields in a malformed record as an index.
    if not isinstance(df.index, pd.RangeIndex):
        raise ValueError(f"{path.name}: transaction fields do not match the header")
    df.index = pd.RangeIndex(1, len(df) + 1, name="source_record")
    # Two payments in the same minute can look identical. Keep both for review.
    df["possible_duplicate"] = df.duplicated(keep=False)
    for _, col in COLUMNS:
        stripped = df[col].str.strip()
        df[col] = stripped.replace("", pd.NA)

    df["missing_field"] = df[[name for _, name in COLUMNS]].isna().any(axis=1)
    raw_time = df["timestamp"]
    df["timestamp"] = pd.to_datetime(raw_time, format="%Y/%m/%d %H:%M", errors="coerce")
    df["invalid_timestamp"] = raw_time.notna() & df["timestamp"].isna()

    for col in ("amount_paid", "amount_received"):
        raw_amount = df[col]
        amount = pd.to_numeric(raw_amount, errors="coerce").astype("Float64")
        invalid = raw_amount.notna() & (
            amount.isna() | amount.isin([float("inf"), float("-inf")])
        )
        df[f"invalid_{col}"] = invalid | amount.lt(0).fillna(False)
        df[col] = amount.mask(invalid)

    raw_label = df["is_laundering"]
    valid_label = raw_label.isin(["0", "1"])
    df["invalid_label"] = raw_label.notna() & ~valid_label
    df["is_laundering"] = raw_label.where(valid_label).astype("Int8")
    return df
