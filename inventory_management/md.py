
import logging


class BaseAudit:
    """ provides commmon inventory functions"""
    def __init__(self):
        self.processed_ids = []
        self.transaction_numbers = []
        self.dup = []
        self.missing_rows = []

    def check_missing_row_data(self, row, row_num):
        for key in ("transaction_id", "item_code",
                    "transaction_type", "quantity"):

            value = row.get(key)

            if value is None or not value.strip():
                logging.error(
                    f"Missing transaction data at row {row_num} "
                    f"(empty '{key}'): {dict(row)}"
                )
                return True

        return False

    def check_duplicate(self, transaction_id):
        if transaction_id in self.processed_ids:
            self.dup.append(transaction_id)
            logging.warning(f"Duplicate skipped: {transaction_id}")
            return True

        self.processed_ids.append(transaction_id)
        return False

    def find_missing_ids(self):
        self.transaction_numbers.sort()

        miss_ids = []

        for i in range(len(self.transaction_numbers) - 1):
            current = self.transaction_numbers[i]
            next_id = self.transaction_numbers[i + 1]

            if next_id - current > 1:
                for m in range(current + 1, next_id):
                    miss_ids.append(m)

        if miss_ids:
            logging.error(f"Missing transaction IDs: {miss_ids}")

        return miss_ids
