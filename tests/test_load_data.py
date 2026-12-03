import csv
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.load_data import load_data


HEADER = ("Timestamp", "From Bank", "Account", "To Bank", "Account",
          "Amount Received", "Receiving Currency", "Amount Paid",
          "Payment Currency", "Payment Format", "Is Laundering")
TRANSFER = ("2022/09/01 00:20", "001", "0007", "042", "00E03",
            "4.50", "Euro", "5.00", "US Dollar", "Wire", "0")


class LoadDataTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "example.csv"

    def write_csv(self, *rows):
        with self.path.open("w", newline="") as file:
            csv.writer(file).writerows([HEADER, *rows])

    def test_preserves_transfer_roles_currencies_and_repeated_records(self):
        self.write_csv(TRANSFER, TRANSFER)
        data = load_data(self.path)
        self.assertEqual(data.index.tolist(), [1, 2])
        self.assertTrue(data["possible_duplicate"].all())
        row = data.loc[1]
        self.assertEqual((row.sender_bank, row.sender_account), ("001", "0007"))
        self.assertEqual((row.receiver_bank, row.receiver_account), ("042", "00E03"))
        self.assertEqual((row.amount_received, row.receiving_currency), (4.5, "Euro"))
        self.assertEqual((row.amount_paid, row.payment_currency), (5.0, "US Dollar"))

    def test_marks_invalid_and_missing_values(self):
        self.write_csv(("bad date", "001", "0007", "042", "00E03", "inf", "Euro",
                        "", "US Dollar", " Wire ", "9"))
        row = load_data(self.path).loc[1]
        self.assertEqual(row.payment_format, "Wire")
        self.assertTrue(row.missing_field and row.invalid_timestamp)
        self.assertTrue(row.invalid_amount_received and row.invalid_label)
        self.assertFalse(row.invalid_amount_paid)
        self.assertTrue(pd.isna(row.amount_paid) and pd.isna(row.amount_received))
        self.assertTrue(pd.isna(row.timestamp) and pd.isna(row.is_laundering))

    def test_rejects_shifted_fields(self):
        self.write_csv((*TRANSFER, "unexpected field"))
        with self.assertRaises(ValueError):
            load_data(self.path)
