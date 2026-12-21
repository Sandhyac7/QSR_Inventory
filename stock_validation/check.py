
import csv
import logging

from inventory_management.md import BaseAudit
from stock_validation.stock import Stock

class InventoryAudit(BaseAudit):
    """ this is inventory child class"""
    """ loads csv file"""

    def __init__(self, items_file):
        super().__init__()
        self.items = self.load_items(items_file)

    def load_items(self, filename):
        items = {}

        try:
            with open(filename, newline="", encoding="utf-8") as file:

                for row_num, row in enumerate(csv.DictReader(file), start=2):

                    try:
                        code = row["code"].strip()

                        items[code] = Stock(
                            row["name"],
                            int(row["starting"]),
                            int(row["physical"]),
                            int(row["daily_use"]),
                        )

                    except (KeyError, ValueError, TypeError) as err:
                        logging.error(
                            f"Bad item skipped at row {row_num} "
                            f"({dict(row)}): {err}"
                        )

        except FileNotFoundError:
            logging.error(f"Items file not found: {filename}")

        return items

    def process_transaction(self, row, row_num):

        if self.check_missing_row_data(row, row_num):
            self.missing_rows.append(row_num)
            return

        try:
            transaction_id = int(row["transaction_id"].strip())
            item_code = row["item_code"].strip()
            transaction_type = row["transaction_type"].strip().upper()
            quantity = int(row["quantity"].strip())

            if item_code not in self.items:
                raise KeyError(f"Unknown item_code: {item_code}")

            if transaction_type not in ("IN", "OUT"):
                raise ValueError(
                    f"Invalid transaction_type: {transaction_type}"
                )

            if quantity <= 0:
                raise ValueError(
                    f"quantity must be positive, got {quantity}"
                )

            if self.check_duplicate(transaction_id):
                return

            self.transaction_numbers.append(transaction_id)

            if transaction_type == "IN":
                self.items[item_code].incoming += quantity
            else:
                self.items[item_code].outgoing += quantity

        except (KeyError, ValueError) as err:
            self.missing_rows.append(row_num)

            logging.error(
                f"Bad transaction skipped at row {row_num} "
                f"({dict(row)}): {err}"
            )

    def transaction_error(self, transaction_file):

        try:
            with open(
                transaction_file,
                newline="",
                encoding="utf-8"
            ) as file:

                reader = csv.DictReader(file)

                for row_num, row in enumerate(reader, start=2):
                    self.process_transaction(row, row_num)

        except FileNotFoundError:
            logging.error(
                f"Transactions file not found: {transaction_file}"
            )
            return

        miss_ids = self.find_missing_ids()

        self.write_and_print_report(miss_ids)

    def write_and_print_report(self, miss_ids):

        lines = [
            "QSR STOCK MISMATCH REPORT",
            f"Duplicate Transactions : {self.dup or 'None'}",
            f"Missing Transaction IDs: {miss_ids or 'None'}",
            f"Missing Row Entries    : {self.missing_rows or 'None'}",
            "",
        ]

        for item in self.items.values():

            diff = item.difference()
            unusual = item.outgoing > (item.daily_use * 1.5)

            if diff == 0 and not unusual:
                lines.append(
                    f"[OK] {item.name}: Matches ({item.physical})"
                )
                continue

            lines.append(f"[MISMATCH] {item.name}")

            lines.append(
                f"  Expected: {item.expected_stock()} | "
                f"Physical: {item.physical} | Diff: {diff:+}"
            )

            if unusual:
                lines.append(
                    "* Alert: Unusually high consumption today."
                )

            if item.reason():
                lines.append(
                    f"* Possible Reason: {item.reason()}"
                )

            if self.dup or miss_ids or self.missing_rows:
                lines.append(
                    "* Possible Reason: Duplicate or missing "
                    "transaction in system count."
                )

            lines.append("")

        report = "\n".join(lines) + "\n"

        with open(
            "mismatch_report.txt",
            "w",
            encoding="utf-8"
        ) as file:
            file.write(report)

        print("\n" + report)
