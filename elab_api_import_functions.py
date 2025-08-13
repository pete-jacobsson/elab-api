
import pandas as pd
import re
import requests
import shutil

from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional


#########################################################################################
### GET functions
#########################################################################################

def import_sulfur_v3(token: str, base_path: str, experiment_id: int) -> dict:
    """
    Connects to the elabFTW API and downloads the JSON for an experiment.

    Args:
        token: The API token for authentication.
        base_path: The base URL of the elabFTW instance.
        experiment_id: The ID of the target experiment.

    Returns:
        A dictionary containing the raw JSON data of the experiment.

    Raises:
        Exception: If the API request fails due to connection issues,
                   authentication errors, or if the experiment is not found.
    """
    # Sanitize base_path to prevent issues with trailing slashes and construct URL
    api_url = f"{base_path.strip('/')}/api/v2/experiments/{experiment_id}"
    headers = {"Authorization": f"{token}"}

    try:
        response = requests.get(api_url, headers=headers)

        # Check the response status code for errors
        if response.status_code == 200:
            return response.json()
        elif response.status_code == 401:
            raise Exception("API Error 401: Unauthorized. Please check your API token and its permissions.")
        elif response.status_code == 404:
            raise Exception(f"API Error 404: Experiment with ID '{experiment_id}' not found.")
        else:
            # Raise a more general exception for other HTTP errors
            raise Exception(f"API Error {response.status_code}: {response.text}")

    except requests.exceptions.ConnectionError as e:
        raise Exception(f"Connection Error: Could not connect to the server at '{base_path}'. Please check the URL and your network connection.") from e
    except Exception as e:
        # Re-raise any other exceptions, including our custom ones
        raise e







#########################################################################################
### Extract functions
#########################################################################################


def extract_sulfur_v3(experiment_json: dict) -> dict:
    """
    Orchestrates the data extraction process by calling helper functions.
    
    (This function is unchanged as the logic was correctly delegated to its helpers).

    Args:
        experiment_json: The raw dictionary of the experiment from the API.

    Returns:
        A structured dictionary containing shared data and a nested dictionary
        for each valid sample found in the experiment.
    """
    # 1. Call helper to extract properties into a lookup table
    try:
        properties = _extract_properties(experiment_json)
    except NameError:
        raise NameError("Helper function '_extract_properties' is not yet defined.")
    except Exception as e:
        raise Exception(f"An error occurred in '_extract_properties': {e}")

    # 2. Call helper to extract shared, experiment-wide data
    try:
        # This now automatically gets the new timestamp fields
        shared_data = _extract_shared_data(experiment_json, properties)
    except NameError:
        raise NameError("Helper function '_extract_shared_data' is not yet defined.")
    except Exception as e:
        raise Exception(f"An error occurred in '_extract_shared_data': {e}")

    # 3. Call helper to extract data for each individual sample
    try:
        sample_data = _extract_sample_data(properties)
    except NameError:
        raise NameError("Helper function '_extract_sample_data' is not yet defined.")
    except Exception as e:
        raise Exception(f"An error occurred in '_extract_sample_data': {e}")

    # 4. Final validation and structuring
    if not sample_data:
        raise ValueError("Extraction complete, but no valid samples were found.")

    results = {
        'shared_data': shared_data,
        'samples': sample_data
    }

    return results



def _extract_properties(experiment_json: dict) -> dict:
    """
    (Internal Helper) Extracts the key-value data from the 'extra_fields'
    section of a live experiment's JSON for efficient data lookup.

    Args:
        experiment_json: The raw dictionary of the experiment from the API.

    Returns:
        A dictionary where keys are the field names (propertyID) and values are
        the corresponding entered values.

    Raises:
        ValueError: If the experiment JSON is missing the expected structure
                    ('metadata_decoded' -> 'extra_fields').
    """
    # 1. Validate the path to the extra fields data
    try:
        # Access the dictionary of all extra fields
        extra_fields = experiment_json['metadata_decoded']['extra_fields']
    except KeyError:
        raise ValueError("Cannot extract properties: The JSON is missing the 'metadata_decoded' or 'extra_fields' section.")
    except TypeError:
         raise ValueError("Cannot extract properties: 'metadata_decoded' is not structured as expected.")


    # 2. Use a dictionary comprehension to extract the final 'value' from each field's details.
    # The .get() method provides robustness against missing 'value' keys.
    properties = {
        field_name: details.get('value', '')
        for field_name, details in extra_fields.items()
    }

    return properties


def _extract_shared_data(experiment_json: dict, properties: dict) -> dict:
    """
    (Internal Helper) Extracts data points common to all samples.

    This includes top-level metadata from the main experiment JSON and shared
    custom field values (like runtimes and conditions) from the pre-processed
    properties dictionary.

    Args:
        experiment_json: The raw dictionary of the experiment from the API.
        properties: The lookup dictionary of custom fields created by
                    `_extract_properties`.

    Returns:
        A dictionary containing all shared data points for the experiment.
    """
    shared_data = {
        # Top-level metadata
        'owner': experiment_json.get('fullname', 'Unknown User'),
        'last_modified': experiment_json.get('modified_at'),

        # AVS Conditions and Runtimes
        'AVS Temperature': properties.get('AVS Extraction Temperature'),
        'AVS Humidity': properties.get('AVS Extraction Humidity'),
        'N2 Flow Started': properties.get('N2 Flow Started'),
        'N2 Flow Ended': properties.get('N2 Flow Ended'),
        'HCl Injection Started': properties.get('HCl Injection Started'),
        'HCl Injection Ended': properties.get('HCl Injection Ended'),
        'Heating Started': properties.get('Heating Started'),
        'Heating Ended': properties.get('Heating Ended'),
        'Cooling Started': properties.get('Cooling Started'),
        'Cooling Ended': properties.get('Cooling Ended'),

        # CRS Conditions and Runtimes
        'CRS Temperature': properties.get('CRS Extraction Temperature'),
        'CRS Humidity': properties.get('CRS Extraction Humidity'),
        'CRS N2 Flow Started': properties.get('CRS N2 Flow Started'),
        'CRS N2 Flow Ended': properties.get('CRS N2 Flow Ended'),
        'CRS HCl Injection Started': properties.get('CRS HCl Injection Started'),
        'CRS HCl Injection Ended': properties.get('CRS HCl Injection Ended'),
        'CRS Heating Started': properties.get('CRS Heating Started'),
        'CRS Heating Ended': properties.get('CRS Heating Ended'),
    }
    
    return shared_data


def _extract_sample_data(properties: dict) -> dict:
    """
    (Internal Helper) Extracts the data for each valid sample (up to 4).

    It iterates through potential samples and extracts their specific data points
    from the pre-processed properties dictionary. The process stops if a
    sample with no name is found.

    Args:
        properties: The lookup dictionary of custom fields created by
                    `_extract_properties`.

    Returns:
        A nested dictionary where each key is the sample identifier
        (e.g., 'Sample 1') and the value is another dictionary containing
        that sample's data.
    """
    samples_data = {}

    # Iterate from sample 1 to 4
    for i in range(1, 5):
        sample_name = properties.get(f"Sample {i} Name")

        # If the sample name is empty or missing, assume no more valid samples
        # exist and stop the loop.
        if not sample_name:
            break

        # If the sample is valid, create a dictionary with its data using
        # .get() to prevent errors if a field was left blank.
        sample_key = f"Sample {i}"
        samples_data[sample_key] = {
            'Sample Name': sample_name,
            'Sample Weight': properties.get(f"Sample {i} Weight [g]"),
            'SnCl2 Weight': properties.get(f"Sample {i} SnCl2 Weight [g]"),
            'AVS Empty Filter': properties.get(f"Sample {i} AVS Empty Filter [g]"),
            'AVS Filter + Sample': properties.get(f"Sample {i} AVS Filter + Sample [g]"),
            'CRS Empty Filter': properties.get(f"Sample {i} CRS Empty Filter [g]"),
            'CRS Filter + Sample': properties.get(f"Sample {i} CRS Filter + Sample [g]"),
            'Sulphate Empty Filter': properties.get(f"Sample {i} Sulphate Empty Filter [g]"),
            'Sulphate Filter + Sample': properties.get(f"Sample {i} Sulphate Filter + Sample [g]"),
        }

    return samples_data








#########################################################################################
### Calculate functions
#########################################################################################

def _format_duration_hh_mm(start_str: Optional[str], end_str: Optional[str]) -> Optional[str]:
    """
    (Internal Helper) Parses two timestamp strings and returns the duration
    in hh:mm format. Returns None if either string is invalid or missing.
    """
    if not start_str or not end_str:
        return None
    
    time_format = "%Y-%m-%dT%H:%M"

    try:
        start_time = datetime.strptime(start_str, time_format)
        end_time = datetime.strptime(end_str, time_format)
        
        if end_time < start_time:
            return None  # Invalid duration
            
        delta = end_time - start_time
        
        # Convert total duration to minutes and round to the nearest minute
        total_minutes = round(delta.total_seconds() / 60)
        
        # Calculate hours and remaining minutes
        hours = total_minutes // 60
        minutes = total_minutes % 60
        
        # Format into a zero-padded "hh:mm" string
        return f"{hours:02d}:{minutes:02d}"

    except (ValueError, TypeError):
        # Handles cases where the string is malformed or not a string
        return None




def calculate_times_sulfur_v3(extracted_data: dict) -> dict:
    """
    Calculates the duration of each process step and formats it as hh:mm.

    This function takes the extracted data, finds the start and end timestamp
    strings for each runtime event, and computes the duration.

    Args:
        extracted_data: The dictionary containing the 'shared_data' with
                        timestamp strings.

    Returns:
        A dictionary mapping final time column headers to the calculated
        duration as an "hh:mm" string (e.g., {'AVS N2 time': '01:32'}).
    """
    timestamps = extracted_data.get('shared_data', {})
    durations = {}
    
    process_steps = {
        # Final Column Name: (Start Key, End Key)
        'AVS N2 time': ('N2 Flow Started', 'N2 Flow Ended'),
        'AVS HCl + cold time': ('HCl Injection Started', 'HCl Injection Ended'),
        'AVS heating time': ('Heating Started', 'Heating Ended'),
        'AVS cooling time': ('Cooling Started', 'Cooling Ended'),
        'CRS N2 time': ('CRS N2 Flow Started', 'CRS N2 Flow Ended'),
        'CRS HCl + cold time': ('CRS HCl Injection Started', 'CRS HCl Injection Ended'),
        'CRS heating time': ('CRS Heating Started', 'CRS Heating Ended'),
    }

    for result_key, (start_key, end_key) in process_steps.items():
        start_ts = timestamps.get(start_key)
        end_ts = timestamps.get(end_key)
        
        # Use the new helper to perform the calculation and formatting
        duration_str = _format_duration_hh_mm(start_ts, end_ts)
        durations[result_key] = duration_str
        
    return durations




def calculate_masses_sulfur_v3(sulfur_df: pd.DataFrame) -> pd.DataFrame:
    """
    Performs mass calculations and cleans the DataFrame.

    This function calculates the net mass output for each extraction step
    by subtracting the empty filter weight from the filter + sample weight.
    It also handles the conversion of data from strings to numbers and drops
    the intermediate columns.

    Args:
        sulfur_df: The DataFrame from the format_sulfur_v3 function,
                   containing the raw weight columns.

    Returns:
        The DataFrame with new calculated mass columns and intermediate
        columns removed.
    """
    df = sulfur_df.copy()

    # Define all columns that contain raw weights for calculation
    weight_cols = [
        'AVS Empty Filter', 'AVS Filter + Sample',
        'CRS Empty Filter', 'CRS Filter + Sample',
        'Sulphate Empty Filter', 'Sulphate Filter + Sample'
    ]

    # Convert all weight columns to a numeric type for calculations.
    # The `errors='coerce'` argument is crucial: it will automatically turn any
    # non-numeric values (like an empty string) into NaN (Not a Number),
    # preventing crashes and correctly representing missing data.
    for col in weight_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    # Calculate the net mass for each extraction step
    df['AVS mass out'] = df['AVS Filter + Sample'] - df['AVS Empty Filter']
    df['CRS mass out'] = df['CRS Filter + Sample'] - df['CRS Empty Filter']
    # Note: Using 'Sulphate' to match the extracted field name
    df['Sulfate mass out'] = df['Sulphate Filter + Sample'] - df['Sulphate Empty Filter']

    # Drop the original raw weight columns as they are no longer needed
    df.drop(columns=weight_cols, inplace=True)

    return df





#########################################################################################
### Format functions
#########################################################################################

def format_sulfur_v3(extracted_data: Dict) -> pd.DataFrame:
    """
    Transforms the structured dictionary of raw data into a flat pandas DataFrame.

    This function takes the nested dictionary from the extraction step, flattens
    it by combining shared data with each sample's specific data, and
    creates a DataFrame suitable for calculations and export.

    Args:
        extracted_data: The Python dictionary from `extract_sulfur_v3`,
                        containing 'shared_data' and 'samples' keys.

    Returns:
        A pandas DataFrame where each row corresponds to a sample.
    """
    shared_data = extracted_data.get('shared_data', {})
    samples_data = extracted_data.get('samples', {})

    if not samples_data:
        return pd.DataFrame()  # Return an empty DataFrame if there are no samples

    records = []
    # Iterate through each sample in the nested dictionary
    for sample_details in samples_data.values():
        # For each sample, create a new record for our table.
        # Start with a copy of the shared, experiment-wide data...
        row_data = shared_data.copy()
        # ...and then merge in the data for the specific sample.
        row_data.update(sample_details)
        records.append(row_data)

    # Convert the list of flat records into a DataFrame
    df = pd.DataFrame(records)

    return df



def append_process_times(sulfur_df: pd.DataFrame, times_dict: Dict) -> pd.DataFrame:
    """
    Appends the calculated process time durations to the main DataFrame.

    Each duration from the times_dict is added as a new column. Pandas
    automatically broadcasts the single duration value to all rows in the
    DataFrame.

    Args:
        sulfur_df: The DataFrame after mass calculations.
        times_dict: A dictionary of calculated durations, where keys are the
                    desired column names (e.g., 'AVS N2 time').

    Returns:
        The final DataFrame with all calculated mass and time columns.
    """
    # Use the .assign() method to create new columns from the dictionary.
    # The ** operator unpacks the `times_dict` into keyword arguments,
    # which is exactly what .assign() expects. This is a clean and
    # efficient way to add multiple columns from a dictionary at once.
    df_with_times = sulfur_df.assign(**times_dict)
    
    return df_with_times



def finalize_dataframe_sulfur_v3(df_in: pd.DataFrame) -> pd.DataFrame:
    """
    Finalizes the DataFrame to match the project specification.

    This function handles the final column renaming and reordering to ensure
    the output is clean, consistent, and matches the required format.

    Args:
        df_in: The DataFrame after all data extraction and calculations.

    Returns:
        The final, formatted pandas DataFrame ready for saving.
    """
    df = df_in.copy()

    # 1. Define the mapping for column renaming to match the spec
    column_rename_map = {
        'Sample Name': 'Sample ID',
        'Sample Weight': 'Sample mass',
        'SnCl2 Weight': 'SnCl2 mass',
        'owner': 'Experiment Owner',
        'last_modified': 'Extraction complete date',
        'AVS Temperature': 'AVS temperature',
        'AVS Humidity': 'AVS humidity',
        'CRS Temperature': 'CRS temperature',
        'CRS Humidity': 'CRS humidity'
    }
    df.rename(columns=column_rename_map, inplace=True)

    # 2. Define the exact final order of columns as per the specification
    final_column_order = [
        'Sample ID', 'Sample mass', 'SnCl2 mass', 'AVS mass out',
        'CRS mass out', 'Sulfate mass out', 'AVS temperature',
        'AVS humidity', 'AVS N2 time', 'AVS HCl + cold time',
        'AVS heating time', 'AVS cooling time', 'CRS temperature',
        'CRS humidity', 'CRS N2 time', 'CRS HCl + cold time',
        'CRS heating time', 'CRS cooling time',
        'Extraction complete date', 'Experiment Owner'
    ]
    
    # 3. Filter the final order list to include only columns that actually
    #    exist in our DataFrame. This prevents errors if a column is missing.
    ordered_cols_that_exist = [col for col in final_column_order if col in df.columns]
    
    # 4. Reorder the DataFrame according to the filtered list
    final_df = df[ordered_cols_that_exist]

    return final_df






#########################################################################################
### Excel save functions
#########################################################################################

def _validate_excel_save(saved_path: Path, new_df: pd.DataFrame):
    """
    (Internal Helper) Validates that the data was saved correctly to Excel.

    It reads the last N rows from the saved file (where N is the length of
    the new data) and asserts that they are identical to the DataFrame that
    was meant to be appended.

    Args:
        saved_path: The path to the saved Excel file.
        new_df: The DataFrame containing the new rows that were just added.

    Raises:
        ValueError: If the validation fails, indicating a mismatch.
    """
    try:
        saved_df = pd.read_excel(saved_path)
        last_rows = saved_df.tail(len(new_df))

        df_to_check = new_df.copy()
        df_from_file = last_rows.copy()

        # --- UPDATED LOGIC to resolve FutureWarning ---
        # Explicitly try to convert columns to a numeric type. If the conversion
        # fails with a ValueError (because the column contains non-numeric text
        # like 'Sample A'), catch the error and do nothing, leaving the column
        # as is. This replaces the deprecated `errors='ignore'`.
        for col in df_to_check.columns:
            try:
                df_to_check[col] = pd.to_numeric(df_to_check[col])
            except ValueError:
                pass  # Column is not numeric, leave as object type.
        
        for col in df_from_file.columns:
            try:
                df_from_file[col] = pd.to_numeric(df_from_file[col])
            except ValueError:
                pass  # Column is not numeric, leave as object type.

        # Use the pandas testing utility with check_dtype=False for robustness.
        pd.testing.assert_frame_equal(
            df_to_check.reset_index(drop=True),
            df_from_file.reset_index(drop=True),
            check_dtype=False
        )
    except FileNotFoundError:
        raise ValueError(f"Validation failed: Output file not found at {saved_path}")
    except Exception as e:
        raise ValueError(f"Validation failed: The saved data does not match the original DataFrame. Reason: {e}")



def save_to_excel(df: pd.DataFrame, output_path: Path, backup_dir: Optional[Path] = None):
    """
    Saves the final DataFrame to an Excel file with backups and validation.

    If a backup_dir is provided and the output file already exists, it first
    creates a timestamped backup in that directory. If the backup directory
    does not exist, it will be created.

    Args:
        df: The final, formatted DataFrame to save.
        output_path: The path for the output Excel file.
        backup_dir: (Optional) The directory to store backups.
    """
    if df.empty:
        raise ValueError("The final DataFrame is empty. This likely means no valid samples were extracted. Aborting save.")

    try:
        if output_path.exists():
            # --- 1. Create a timestamped backup if a backup_dir is specified ---
            if backup_dir:
                # Create the backup directory if it doesn't exist
                backup_dir.mkdir(parents=True, exist_ok=True)
                
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                backup_filename = f"{output_path.stem}_backup_{timestamp}{output_path.suffix}"
                backup_path = backup_dir / backup_filename
                
                shutil.copy(output_path, backup_path)
                print(f"  -> Created backup of existing file at: {backup_path}")

            # --- 2. Append data ---
            existing_df = pd.read_excel(output_path)
            combined_df = pd.concat([existing_df, df], ignore_index=True)
            combined_df.to_excel(output_path, index=False)
            print(f"  -> Appended {len(df)} new rows to {output_path}")

        else:
            # --- 3. Create new file ---
            df.to_excel(output_path, index=False)
            print(f"  -> Created new file with {len(df)} rows at {output_path}")
        
        # --- 4. Validate the save ---
        print("  -> Validating saved data...")
        _validate_excel_save(output_path, df)
        print("  -> Validation successful.")

    except Exception as e:
        raise Exception(f"Failed during the save process: {e}")


