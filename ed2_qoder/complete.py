import csv
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, List
import uuid

import pandas as pd

from loadData import (
    load_bank_codes,
    load_merchants,
    load_redemptions,
)


BANK_FILE = "BankCode.csv"
MERCHANT_FILE = "Merchant.csv"


@dataclass
class ReimbursementRecord:
    Merchant_ID: str
    Merchant_Name: str
    Reimburse_ID: str
    Reimburse_Date: str
    Transaction_Date: str
    Amount_Reimbursed: float
    Bank_Account: str
    Remarks: str

    def to_csv_row(self) -> List[str]:
        return [
            self.Merchant_ID,
            self.Merchant_Name,
            self.Reimburse_ID,
            self.Reimburse_Date,
            self.Transaction_Date,
            f"${self.Amount_Reimbursed:.2f}",
            self.Bank_Account,
            self.Remarks,
        ]


# -------------------- Sub-problem algorithms --------------------
# A1: Using pandas groupby (DataFrame-based)

def aggregate_redemptions_pandas(red_df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate Amount_Redeemed per Merchant_ID and transaction date using pandas."""
    if red_df is None or red_df.empty:
        return pd.DataFrame()

    # Convert Amount_Redeemed to numeric (strip leading '$')
    tmp = red_df.copy()
    tmp["Amount_Redeemed"] = (
        tmp["Amount_Redeemed"].astype(str).str.replace("$", "", regex=False).astype(float)
    )

    # Extract Transaction_Date (YYYY-MM-DD)
    tmp["Transaction_Date"] = tmp["Transaction_Date_Time"].str.slice(0, 8)

    grouped = (
        tmp.groupby(["Merchant_ID", "Transaction_Date"], as_index=False)["Amount_Redeemed"].sum()
    )
    return grouped


# A2: Pure Python aggregation using list/dict (non-DataFrame)

def aggregate_redemptions_dict(red_rows: List[Dict[str, str]]) -> Dict[str, float]:
    """Aggregate using dictionary keyed by (Merchant_ID, Transaction_Date)."""
    totals: Dict[str, float] = {}
    for row in red_rows:
        tx_dt = str(row["Transaction_Date_Time"])
        date_part = tx_dt[:8]
        key = f"{row['Merchant_ID']}|{date_part}"

        amount_str = str(row["Amount_Redeemed"]).replace("$", "")
        try:
            amount = float(amount_str)
        except ValueError:
            continue

        if key in totals:
            totals[key] += amount
        else:
            totals[key] = amount
    return totals


# B1: Join using pandas merge

def join_merchant_bank_pandas(
    merchant_df: pd.DataFrame, bank_df: pd.DataFrame
) -> pd.DataFrame:
    if merchant_df is None or merchant_df.empty:
        return pd.DataFrame()
    if bank_df is None or bank_df.empty:
        return merchant_df.copy()

    merged = merchant_df.merge(bank_df, on=["Bank_Code", "Branch_Code"], how="left")
    return merged


# B2: Join using dictionaries (non-DataFrame)

def join_merchant_bank_dict(
    merchants: List[Dict[str, str]], banks: List[Dict[str, str]]
) -> List[Dict[str, str]]:
    bank_index: Dict[str, Dict[str, str]] = {}
    for b in banks:
        key = f"{b['Bank_Code']}|{b['Branch_Code']}"
        bank_index[key] = b

    result: List[Dict[str, str]] = []
    for m in merchants:
        key = f"{m['Bank_Code']}|{m['Branch_Code']}"
        combined = dict(m)
        bank_info = bank_index.get(key)
        if bank_info:
            for k, v in bank_info.items():
                if k not in combined:
                    combined[k] = v
        result.append(combined)
    return result


# -------------------- Final chosen algorithms (for complete.py) --------------------
# Here we hardcode the choices according to analysis (Option B from FAQ)


def load_inputs(base_dir: str, red_file: str):
    base_path = Path(base_dir)
    bank_df = load_bank_codes(str(base_path / BANK_FILE))
    merchant_df = load_merchants(str(base_path / MERCHANT_FILE))
    red_df = load_redemptions(str(base_path / red_file))
    return bank_df, merchant_df, red_df


def get_next_sequence_number(base_path: Path, swift_code: str, date_str: str) -> int:
    """Find next available sequence number for this bank and date."""
    existing_files = list(base_path.glob(f"{swift_code}_{date_str}_??.csv"))
    if not existing_files:
        return 1
    
    max_seq = 0
    for f in existing_files:
        try:
            seq_part = f.name.split('_')[-1].replace('.csv', '')
            if seq_part.isdigit():
                max_seq = max(max_seq, int(seq_part))
        except:
            continue
    return max_seq + 1


def generate_reimbursements_for_run(
    base_dir: str,
    red_file: str,
    reimburse_date: str,
    run_sequence: int = None,  # Auto-detect if None
) -> None:
    """Main entry: generate one reimbursement CSV per bank for a single run.

    - base_dir: folder containing all CSV files
    - red_file: e.g. Redeem2025110208.csv
    - reimburse_date: YYYYMMDD (date of reimbursement)
    - run_sequence: If None, auto-detect next available sequence number for same bank/date
    """
    bank_df, merchant_df, red_df = load_inputs(base_dir, red_file)

    if red_df is None or red_df.empty:
        print("No redemptions found, nothing to reimburse.")
        return

    # 1) use pandas-based aggregation as final choice
    agg_df = aggregate_redemptions_pandas(red_df)

    # 2) join merchant and bank information (pandas join is chosen)
    enriched_merchants = join_merchant_bank_pandas(merchant_df, bank_df)

    # Index merchant info by Merchant_ID
    merchant_index: Dict[str, Dict[str, str]] = {}
    for _, row in enriched_merchants.iterrows():
        merchant_index[str(row["Merchant_ID"])] = row.to_dict()

    # 3) Build reimbursement records per bank
    reimburse_date_obj = datetime.strptime(reimburse_date, "%Y%m%d")
    reimburse_date_str = reimburse_date_obj.strftime("%Y-%m-%d")

    # Dict[swift_code -> List[ReimbursementRecord]]
    per_bank: Dict[str, List[ReimbursementRecord]] = {}

    for _, row in agg_df.iterrows():
        merchant_id = str(row["Merchant_ID"])
        tx_date_raw = str(row["Transaction_Date"])
        # convert YYYYMMDD to YYYY-MM-DD
        tx_dt = datetime.strptime(tx_date_raw, "%Y%m%d")
        tx_date_str = tx_dt.strftime("%Y-%m-%d")

        total_amount = float(row["Amount_Redeemed"])

        m_info = merchant_index.get(merchant_id)
        if not m_info:
            continue

        bank_account = str(m_info.get("Account_Number", ""))
        merchant_name = str(m_info.get("Merchant_Name", ""))
        swift_code = str(m_info.get("SWIFT_Code", "")) or "UNKNOWN"

        # Use UUID suffix to ensure uniqueness across runs
        unique_suffix = str(uuid.uuid4()).split('-')[-1][:6]
        reimburse_id = f"TX{reimburse_date}{merchant_id}{tx_date_raw}{unique_suffix}"

        rec = ReimbursementRecord(
            Merchant_ID=merchant_id,
            Merchant_Name=merchant_name,
            Reimburse_ID=reimburse_id,
            Reimburse_Date=reimburse_date_str,
            Transaction_Date=tx_date_str,
            Amount_Reimbursed=total_amount,
            Bank_Account=bank_account,
            Remarks="CDC Voucher",
        )

        per_bank.setdefault(swift_code, []).append(rec)

    # 4) Write out one CSV per bank
    base_path = Path(base_dir)
    for swift, records in per_bank.items():
        # Auto-detect sequence number if not provided
        final_seq = run_sequence if run_sequence is not None else get_next_sequence_number(base_path, swift, reimburse_date)
        seq_str = f"{final_seq:02d}"
        out_name = f"{swift}_{reimburse_date}_{seq_str}.csv"
        out_path = base_path / out_name

        with out_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(
                [
                    "Merchant_ID",
                    "Merchant_Name",
                    "Reimburse_ID",
                    "Reimburse_Date",
                    "Transaction_Date",
                    "Amount_Reimbursed",
                    "Bank_Account",
                    "Remarks",
                ]
            )
            for rec in records:
                writer.writerow(rec.to_csv_row())

        print(f"Generated reimbursement file: {out_name}")


if __name__ == "__main__":
    # Example: process a single redemption file as a run
    import argparse

    parser = argparse.ArgumentParser(description="Generate reimbursement CSV files per bank.")
    parser.add_argument("redemption_file", help="Redemption CSV file name, e.g. Redeem2025110208.csv")
    parser.add_argument("reimburse_date", help="Reimbursement date in YYYYMMDD")
    parser.add_argument(
        "--seq",
        type=int,
        default=1,
        help="Transfer sequence number for same bank and day (01-99)",
    )

    args = parser.parse_args()

    generate_reimbursements_for_run(
        base_dir=".",
        red_file=args.redemption_file,
        reimburse_date=args.reimburse_date,
        run_sequence=args.seq,
    )
