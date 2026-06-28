import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

BANK_CODE_FILE = "BankCode.csv"
MERCHANT_FILE = "Merchant.csv"

DENOMINATIONS = [2.00, 5.00, 10.00]


def load_merchants(base_dir: str = "."):
    base_path = Path(base_dir)
    merchant_path = base_path / MERCHANT_FILE
    merchants = []
    with merchant_path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            merchants.append(row)
    return merchants


def generate_redemptions_for_day(date_str: str, base_dir: str = ".", avg_tx_per_hour: int = 20):
    """Generate RedeemYYYYMMDDhh.csv files (24 files) for a given date (YYYYMMDD)."""
    base_path = Path(base_dir)
    merchants = load_merchants(base_dir)

    date = datetime.strptime(date_str, "%Y%m%d")

    random.seed(123)

    for hour in range(24):
        hh = f"{hour:02d}"
        filename = f"Redeem{date_str}{hh}.csv"
        file_path = base_path / filename

        fieldnames = [
            "Transaction_ID",
            "Household_ID",
            "Merchant_ID",
            "Transaction_Date_Time",
            "Voucher_Code",
            "Denomination_Used",
            "Amount_Redeemed",
            "Payment_Status",
            "Remarks",
        ]

        with file_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()

            # Poisson-like variability using uniform around avg
            num_tx = max(1, int(random.uniform(avg_tx_per_hour * 0.5, avg_tx_per_hour * 1.5)))

            for t in range(num_tx):
                merchant = random.choice(merchants)
                merchant_id = merchant["Merchant_ID"]

                # Transaction base time within this hour
                minute = random.randint(0, 59)
                second = random.randint(0, 59)
                tx_dt = date + timedelta(hours=hour, minutes=minute, seconds=second)
                tx_dt_str = tx_dt.strftime("%Y%m%d%H%M%S")

                transaction_id = f"TX{date_str}{hh}{t:04d}"
                household_id = f"H{random.randint(10000000000, 99999999999)}"

                # Each transaction may have 1-3 voucher rows
                num_vouchers = random.randint(1, 3)
                # Denominations used per row
                voucher_denoms = [random.choice(DENOMINATIONS) for _ in range(num_vouchers)]
                total_amount = sum(voucher_denoms)

                for idx, denom in enumerate(voucher_denoms, start=1):
                    voucher_code = f"V{random.randint(0, 9999999):07d}"
                    denom_str = f"${denom:.2f}"
                    amount_str = f"${total_amount:.2f}"
                    if idx == num_vouchers:
                        remarks = "Final denomination used"
                    else:
                        remarks = str(idx)

                    writer.writerow(
                        {
                            "Transaction_ID": transaction_id,
                            "Household_ID": household_id,
                            "Merchant_ID": merchant_id,
                            "Transaction_Date_Time": tx_dt_str,
                            "Voucher_Code": voucher_code,
                            "Denomination_Used": denom_str,
                            "Amount_Redeemed": amount_str,
                            "Payment_Status": "Completed",
                            "Remarks": remarks,
                        }
                    )


if __name__ == "__main__":
    # default example date from assignment sample
    generate_redemptions_for_day("20251102")
    print("Generated RedeemYYYYMMDDhh.csv files for 2025-11-02 in current folder.")
