# Money Mule Ring Detector

Detecting organized fraud rings by modeling bank transactions as a graph,
instead of flagging single transactions in isolation.

## Problem
Money mule networks move illicit funds through chains of accounts to hide
the source. Per-transaction rules miss these because each individual
transfer looks normal. The pattern only shows up in how accounts connect.

## Dataset
The loader supports IBM AMLworld HI-Small. Each row is a simulated transfer between
two bank accounts. See [issue #1](https://github.com/solitary-reaper15/mule-ring-detector/issues/1)
for the proposed dataset and duplicate policy.

## Approach
...

## Results
| Method | Precision | Recall | F1 |
|--------|-----------|--------|----|


(Add a graph visualization of a detected ring here.)

## Limitations
What didn't work, class imbalance issues, synthetic data caveats,
what you'd do next with real data.

## How to run
Use Python 3.10 or later. Download `HI-Small_Trans.csv` from
[IBM's dataset on Kaggle](https://www.kaggle.com/datasets/ealtman2019/ibm-transactions-for-anti-money-laundering-aml/data?select=HI-Small_Trans.csv)
and save the extracted CSV as `data/raw/HI-Small_Trans.csv`.

```sh
python -m pip install -r requirements.txt
python -c "from src.load_data import load_data; df = load_data(); print(df.shape); print(df.head())"
```

You can also pass a CSV path to `load_data(path)`. The returned dataframe keeps the
original record order. Its `source_record` index starts at 1 after the header.

- IBM uses `Account` twice. The first becomes `sender_account`, the second
  `receiver_account`. Bank and account IDs stay as text to preserve leading zeros.
- Timestamps use the source's local clock values with no timezone attached. Each
  numeric amount stays paired with its payment or receiving currency.
- Blank fields stay missing. Quality flags identify missing fields, invalid dates,
  invalid amounts and unexpected labels. No imputation is applied.
- `possible_duplicate` marks every row matching another across all 11 source
  fields. These rows are kept because separate payments in the same minute can
  look identical and the CSV contains no transaction ID. This flag is for review.
  Exclude quality flags and the `is_laundering` target from model inputs.

## Repo structure
...

## Team
...
