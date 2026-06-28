import csv
from pathlib import Path
from typing import Dict, List, Tuple

from loadData import load_redemptions


BANK_FILE_GLOB = "*_*.csv"  # for reimbursement files like SWIFT_YYYYMMDD_99.csv


def build_redemption_index(base_dir: str, date_str: str) -> Dict[Tuple[str, str], List[Dict[str, str]]]:
    """Build an index keyed by (Merchant_ID, Transaction_Date) for O(1) lookup."""
    base_path = Path(base_dir)
    index: Dict[Tuple[str, str], List[Dict[str, str]]] = {}

    for hour in range(24):
        hh = f"{hour:02d}"
        filename = f"Redeem{date_str}{hh}.csv"
        file_path = base_path / filename
        if not file_path.exists():
            continue
        df = load_redemptions(str(file_path))
        if df is None or df.empty:
            continue
        
        for row in df.to_dict(orient="records"):
            tx_dt = str(row["Transaction_Date_Time"])
            tx_date_yyyy_mm_dd = f"{tx_dt[0:4]}-{tx_dt[4:6]}-{tx_dt[6:8]}"
            key = (str(row["Merchant_ID"]), tx_date_yyyy_mm_dd)
            index.setdefault(key, []).append(row)
    
    return index


def load_redemptions_for_date(base_dir: str, date_str: str) -> List[Dict[str, str]]:
    """Load all RedeemYYYYMMDDhh.csv files for a given date (YYYYMMDD)."""
    base_path = Path(base_dir)
    rows: List[Dict[str, str]] = []

    for hour in range(24):
        hh = f"{hour:02d}"
        filename = f"Redeem{date_str}{hh}.csv"
        file_path = base_path / filename
        if not file_path.exists():
            continue
        df = load_redemptions(str(file_path))
        if df is None or df.empty:
            continue
        rows.extend(df.to_dict(orient="records"))

    return rows


def build_reimbursement_index(base_dir: str) -> Dict[Tuple[str, str], List[Dict[str, str]]]:
    """Build an index keyed by (Merchant_ID, Transaction_Date) for O(1) lookup."""
    base_path = Path(base_dir)
    results: Dict[Tuple[str, str], List[Dict[str, str]]] = {}

    # Iterate over all reimbursement CSVs in the folder
    for csv_path in base_path.glob("*_*.csv"):
        name = csv_path.name
        # rough filter: file name has 2 underscores (SWIFT_YYYYMMDD_99.csv)
        if name.count("_") != 2:
            continue

        with csv_path.open("r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                merchant_id = str(row.get("Merchant_ID", ""))
                tx_date = str(row.get("Transaction_Date", ""))
                key = (merchant_id, tx_date)
                results.setdefault(key, []).append(row)

    return results


def load_reimbursements_for_merchant_date(
    base_dir: str,
    merchant_id: str,
    tx_date_str: str,
) -> List[Dict[str, str]]:
    """Load all reimbursement records for a merchant and transaction date (YYYY-MM-DD)."""
    base_path = Path(base_dir)
    results: List[Dict[str, str]] = []

    # Iterate over all reimbursement CSVs in the folder
    for csv_path in base_path.glob("*_*.csv"):
        name = csv_path.name
        # rough filter: file name has 2 underscores (SWIFT_YYYYMMDD_99.csv)
        if name.count("_") != 2:
            continue

        with csv_path.open("r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get("Merchant_ID") != merchant_id:
                    continue
                if row.get("Transaction_Date") != tx_date_str:
                    continue
                results.append(row)

    return results


def audit_merchant_date(base_dir: str, merchant_id: str, date_input: str) -> Dict[str, any]:
    """Compare total redeemed vs reimbursed for a merchant on a given date.

    date_input: YYYY-MM-DD
    """
    # 1) Build index for O(1) lookup of redemptions
    date_compact = date_input.replace("-", "")
    redemption_index = build_redemption_index(base_dir, date_compact)
    key = (merchant_id, date_input)
    red_rows = redemption_index.get(key, [])

    redeemed_total = 0.0
    redeemed_tx_ids: List[str] = []
    redemption_details: List[Dict[str, str]] = []

    for row in red_rows:
        amt_str = str(row["Amount_Redeemed"]).replace("$", "")
        try:
            amt = float(amt_str)
        except ValueError:
            continue
        redeemed_total += amt
        redeemed_tx_ids.append(str(row["Transaction_ID"]))
        # Store full row for detailed audit
        redemption_details.append(row)

    # 2) Build index for O(1) lookup of reimbursements
    reimbursement_index = build_reimbursement_index(base_dir)
    reimb_rows = reimbursement_index.get(key, [])
    reimb_total = 0.0
    for row in reimb_rows:
        amt_str = str(row.get("Amount_Reimbursed", "")).replace("$", "")
        try:
            amt = float(amt_str)
        except ValueError:
            continue
        reimb_total += amt

    diff = redeemed_total - reimb_total

    return {
        "merchant_id": merchant_id,
        "date": date_input,
        "redeemed_total": redeemed_total,
        "reimbursed_total": reimb_total,
        "difference": diff,
        "num_redemption_rows": len(redeemed_tx_ids),
        "num_reimbursement_rows": len(reimb_rows),
        "redemption_transactions": sorted(set(redeemed_tx_ids)),
        "reimbursement_records": reimb_rows,
        "redemption_details": redemption_details,  # For detailed audit
    }


def save_audit_report(base_dir: str, report: Dict[str, any]) -> str:
    merchant_id = report["merchant_id"]
    date_str = report["date"]
    filename = f"{merchant_id}_{date_str}_audit.csv"
    path = Path(base_dir) / filename

    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Merchant_ID", merchant_id])
        writer.writerow(["Date", date_str])
        writer.writerow(["Redeemed_Total", f"${report['redeemed_total']:.2f}"])
        writer.writerow(["Reimbursed_Total", f"${report['reimbursed_total']:.2f}"])
        writer.writerow(["Difference", f"${report['difference']:.2f}"])
        writer.writerow([])
        writer.writerow([
            "Type",
            "Transaction_ID_or_Reimburse_ID",
            "Amount",
            "Extra",
        ])

        # Write redemption details
        for row in report["redemption_details"]:
            writer.writerow([
                "Redemption",
                row.get("Transaction_ID", ""),
                row.get("Amount_Redeemed", ""),
                f"{row.get('Household_ID', '')} | {row.get('Voucher_Code', '')}"
            ])

        for row in report["reimbursement_records"]:
            writer.writerow(
                [
                    "Reimbursement",
                    row.get("Reimburse_ID", ""),
                    row.get("Amount_Reimbursed", ""),
                    row.get("Reimburse_Date", ""),
                ]
            )

    return str(path)


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Audit CDC reimbursements vs redemptions")
    parser.add_argument("merchant_id", help="Merchant_ID to audit, e.g. M001")
    parser.add_argument(
        "date",
        help="Transaction date to audit in YYYY-MM-DD",
    )

    args = parser.parse_args()

    base_dir = "."
    report = audit_merchant_date(base_dir, args.merchant_id, args.date)

    print("Merchant ID:", report["merchant_id"])
    print("Date:", report["date"])
    print("Total redeemed:", f"${report['redeemed_total']:.2f}")
    print("Total reimbursed:", f"${report['reimbursed_total']:.2f}")
    print("Difference:", f"${report['difference']:.2f}")
    print(
        "Redemption rows:", report["num_redemption_rows"],
        "Reimbursement rows:", report["num_reimbursement_rows"],
    )

    out_path = save_audit_report(base_dir, report)
    print("Audit report saved to:", out_path)


if __name__ == "__main__":
    main()
