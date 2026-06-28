import csv
import random
from datetime import datetime
from pathlib import Path

BANK_CODE_FILE = "BankCode.csv"
MERCHANT_FILE = "Merchant.csv"


def load_bank_codes(base_dir: str = "."):
    """Load bank codes from BankCode.csv and return a list of dicts."""
    base_path = Path(base_dir)
    bank_path = base_path / BANK_CODE_FILE
    banks = []
    with bank_path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            banks.append(row)
    return banks


def generate_merchants(num_merchants: int = 50, base_dir: str = "."):
    """Generate Merchant.csv with realistic sample data based on BankCode.csv."""
    base_path = Path(base_dir)
    banks = load_bank_codes(base_dir)

    merchant_path = base_path / MERCHANT_FILE

    fieldnames = [
        "Merchant_ID",
        "Merchant_Name",
        "UEN",
        "Bank_Name",
        "Bank_Code",
        "Branch_Code",
        "Account_Number",
        "Account_Holder_Name",
        "Registration_Date",
        "Status",
    ]

    random.seed(42)

    with merchant_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        base_date = datetime(2025, 10, 1)
        for i in range(1, num_merchants + 1):
            merchant_id = f"M{i:03d}"
            merchant_name = f"Merchant_{i:03d}"
            uen = f"20{i:05d}A"

            bank = random.choice(banks)
            bank_name = bank["Bank_Name"]
            bank_code = bank["Bank_Code"]
            branch_code = bank["Branch_Code"]

            account_number = f"{random.randint(100,999)}-{random.randint(100,999)}-{random.randint(100,999)}"
            account_holder_name = f"{merchant_name} Pte Ltd"

            reg_date = base_date.strftime("%Y-%m-%d")
            status = "Active"

            writer.writerow(
                {
                    "Merchant_ID": merchant_id,
                    "Merchant_Name": merchant_name,
                    "UEN": uen,
                    "Bank_Name": bank_name,
                    "Bank_Code": bank_code,
                    "Branch_Code": branch_code,
                    "Account_Number": account_number,
                    "Account_Holder_Name": account_holder_name,
                    "Registration_Date": reg_date,
                    "Status": status,
                }
            )


if __name__ == "__main__":
    generate_merchants()
    print(f"Generated {MERCHANT_FILE} based on {BANK_CODE_FILE} in current folder.")
