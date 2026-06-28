import pandas as pd
from typing import Optional
from typing import List
from typing import Dict, Any, Union, List

def load_redemptions_data(file_path: str) -> Optional[pd.DataFrame]:
    """
    Loads a CSV file containing CDC voucher redemption data into a pandas DataFrame.

    Args:
        file_path: The full path (or file name) to the CSV file.
                   Example file name format: RedeemYYYYMMDDHH.csv

    Returns:
        A pandas DataFrame containing the loaded data, or None if an error occurs.
    """
    try:
        # Read the CSV file into a DataFrame
        df = pd.read_csv(file_path)

        # Optional: Perform initial data cleaning/transformation if any

        return df

    except FileNotFoundError:
        print(f"Error: File not found at '{file_path}'")
        return None
    except Exception as e:
        print(f"An error occurred while reading or processing the file: {e}")
        return None



def convert_df_to_list_of_rows(df: pd.DataFrame) -> List[List]:
    """
    Converts a pandas DataFrame into a list of lists, where each inner list 
    represents a row in the DataFrame.

    Args:
        df: The pandas DataFrame to convert.

    Returns:
        A list of lists representing the DataFrame rows.
    """
    if df.empty:
        return []
    
    # Use .values.tolist() for fast conversion of DataFrame contents to a list of lists
    return df.values.tolist()




def convert_df_to_dict(df: pd.DataFrame, orient: str = 'records') -> Union[Dict[Any, Any], List[Dict[Any, Any]]]:
    """
    Converts a pandas DataFrame into a dictionary structure.

    Args:
        df: The pandas DataFrame to convert.
        orient: The format of the resulting dictionary. Common options include:
                'records' (default): [{column -> value}, ...] (List of row dictionaries)
                'list': {column -> [values]}
                'dict': {column -> {index -> value}}
                'index': {index -> {column -> value}}
                'series': {column -> Series(values)}

    Returns:
        A dictionary or list of dictionaries representing the DataFrame.
    """
    if df.empty:
        # Returns an empty list for 'records' orient, and empty dict otherwise.
        return {} if orient not in ['records'] else []
    
    return df.to_dict(orient=orient)



if __name__ == "__main__":
   fileName = "reimbursement.csv"
   redemption_df = load_redemptions_data(fileName)
   if redemption_df is not None:
       print(redemption_df.head()) 
       listRows = convert_df_to_list_of_rows(redemption_df)
       print (listRows[0:5])
       DictRows = convert_df_to_dict(redemption_df)
       print (DictRows[0:5])

