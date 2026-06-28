import pandas as pd
from typing import Optional, List, Dict, Any, Union
from pathlib import Path


def load_csv_to_df(file_path: str) -> Optional[pd.DataFrame]:
    """Generic CSV loader returning a DataFrame, or None on error."""
    try:
        df = pd.read_csv(file_path)
        return df
    except FileNotFoundError:
        print(f"Error: File not found at '{file_path}'")
        return None
    except Exception as e:
        print(f"An error occurred while reading '{file_path}': {e}")
        return None


def clean_redemptions_df(df: pd.DataFrame) -> pd.DataFrame:
    """Basic cleaning for Redemptions dataframe."""
    if df is None or df.empty:
        return df

    cleaned = df.copy()

    # Ensure Transaction_Date_Time is string and keep as-is for complexity fairness
    cleaned["Transaction_Date_Time"] = cleaned["Transaction_Date_Time"].astype(str)

    # Strip spaces from string columns
    for col in cleaned.columns:
        if cleaned[col].dtype == "object":
            cleaned[col] = cleaned[col].astype(str).str.strip()

    return cleaned


def convert_df_to_list_of_rows(df: pd.DataFrame) -> List[List[Any]]:
    if df is None or df.empty:
        return []
    return df.values.tolist()


def convert_df_to_dict(
    df: pd.DataFrame, orient: str = "records"
) -> Union[Dict[Any, Any], List[Dict[str, Any]]]:
    if df is None or df.empty:
        return {} if orient != "records" else []
    return df.to_dict(orient=orient)


def load_bank_codes(path: str) -> Optional[pd.DataFrame]:
    return load_csv_to_df(path)


def load_merchants(path: str) -> Optional[pd.DataFrame]:
    return load_csv_to_df(path)


def load_redemptions(file_path: str) -> Optional[pd.DataFrame]:
    df = load_csv_to_df(file_path)
    if df is None:
        return None
    return clean_redemptions_df(df)


def resolve_path(filename: str, base_dir: str = ".") -> str:
    return str((Path(base_dir) / filename).resolve())


if __name__ == "__main__":
    # Simple manual test when running this file directly
    base_dir = "."
    sample_red_file = resolve_path("reimbursement.csv", base_dir)
    red_df = load_redemptions(sample_red_file)
    if red_df is not None:
        print(red_df.head())
        print(convert_df_to_list_of_rows(red_df)[:3])
