"""
# Sulfur import
*Piotr Jacobsson 03AUG25*

This process imports data from sulfur extraction experiments, draws out the results for each sample and then format those results, perform calculations and sink the outcomes into a .csv file.

The import relies on two files:
* elab_api_import_functions.py
* elab_api_import_runner.py

The former contains all of the custom made functions necessary for this to happen.
The latter is a short script to be fired from the command line or the IDE that essentially only works as an easy human readable for the process in the pull functions.

The scripts were developed with Google Gemini. The process consisted of:
1. Defining the runner specification here (human)
2. Composition of function specifications (Gemini)
3. Review and update of function specifications (human)
4. Generation of the runner script (Gemini).
   * The runner script is written with a thorough print and try/except structure allowing it to also double as a debugging tool in function development and a de facto regression test.
5. Iterative development of the individual functions (Gemini and human).
   * The functions include explicit error/exception caputre for easier issue diagnosis.


## elab_api_import_runner.py specificaction
The script takes on the following information:
* elab base path (https://eln-test-dit-er.unifr.ch for the UAT).
* experiment number (this can be gleaned from the ID field just underneath experiment name).
* token file location - this should ideally be kept off the git repo or under gitignore.
* excel_dst_path specifying where to sink the outputs.
* An optional backup_dir specifying where to store backups.

The script then does the following:
1.  **Import Functions**: Loads the `elab_api_import_functions` module.
2.  **Load Token**: Reads the API token from the specified file.
3.  **Import Data**: Runs `elabapi.import_sulfur_v3` to download the raw experiment JSON.
4.  **Extract Data**: Runs `elabapi.extract_sulfur_v3` to parse the JSON into a structured Python dictionary.
5.  **Calculate Times**: Runs `elabapi.calculate_times_sulfur_v3` on the extracted dictionary to get a new dictionary of calculated time durations.
6.  **Format to DataFrame**: Runs `elabapi.format_sulfur_v3` to transform the extracted dictionary into a preliminary pandas DataFrame.
7.  **Calculate Masses**: Runs `elabapi.calculate_masses_sulfur_v3` to calculate mass outputs and add them as new columns to the DataFrame.
8.  **Append Times**: Runs `elabapi.append_process_times` to add the calculated time durations as new columns to the DataFrame.
9.  **Finalize DataFrame**: Runs `elabapi.finalize_dataframe_sulfur_v3` to rename and reorder columns to match the final specification.
10. **Save to Excel**: Runs `elabapi.save_to_excel` to sink the final, formatted DataFrame into the specified Excel file.

The final table has the following headers:

|Sample ID | Sample mass | SnCl2 mass | AVS mass out | CRS mass out | Sulfate mass out | AVS temperature | AVS humidity | AVS N2 time | AVS HCl + cold time | AVS heating time | AVS cooling time | CRS temperature | CRS humidity | CRS N2 time | CRS HCl + cold time | CRS heating time | CRS cooling time | Extraction complete date | Experiment Owner

---
---

## elab_api_import_functions.py specification

### `elabapi.import_sulfur_v3(token, base_path, experiment_id)`
* **Summary**: This function connects to the elabFTW API and downloads the complete JSON data for a single, specified experiment.
* **Inputs**:
    * `token`: The user's API token for authentication.
    * `base_path`: The base URL of the elabFTW instance.
    * `experiment_id`: The integer ID of the target experiment.
* **Process**:
    1.  Constructs the full API endpoint URL (`.../api/v2/experiments/{experiment_id}`).
    2.  Makes an authenticated GET request.
    3.  Checks for a successful response and raises an error if the request fails.
* **Output**: A Python dictionary containing the raw JSON data of the entire experiment.

---
### `elabapi.extract_sulfur_v3(experiment_json)`
* **Summary**: Orchestrates the data extraction process by calling helper functions to pre-process properties, extract shared data, and extract sample-specific data.
* **Input**:
    * `experiment_json`: The raw Python dictionary from `import_sulfur_v3`.
* **Process**:
    1.  Calls `_extract_properties` to create a fast-lookup dictionary.
    2.  Calls `_extract_shared_data` to get the experiment-wide metadata.
    3.  Calls `_extract_sample_data` to get the data for all valid samples.
    4.  Combines the results into a single, structured dictionary.
* **Output**: A structured Python dictionary with `shared_data` and `samples` keys.


### `elabapi._extract_properties(experiment_json)`
* **Summary**: (Internal Helper) Extracts the key-value data from the `extra_fields` section of a live experiment's JSON.
* **Input**:
    * `experiment_json`: The raw experiment dictionary.
* **Process**:
    1.  Accesses the data at the path `['metadata_decoded']['extra_fields']`.
    2.  Creates a dictionary by iterating through the items, mapping each field name to its corresponding `value`.
* **Output**: A dictionary where keys are field names and values are the entered data (e.g., `{'Sample 1 Name': 'S-01', ...}`).


### `elabapi._extract_shared_data(experiment_json, properties)`
* **Summary**: (Internal Helper) Extracts data points that are common to all samples within the experiment.
* **Inputs**:
    * `experiment_json`: The raw experiment dictionary.
    * `properties`: The lookup dictionary from `_extract_properties`.
* **Process**:
    1.  Extracts top-level metadata `fullname` (as owner) and `modified_at` (as last modified date) from the main JSON structure.
    2.  Uses the `properties` dictionary to find the values for all shared custom fields (Temperatures, Humidities, and all `datetime-local` timestamps).
* **Output**: A dictionary containing all shared data points.


### `elabapi._extract_sample_data(properties)`
* **Summary**: (Internal Helper) Extracts the data for each valid sample (up to 4).
* **Input**:
    * `properties`: The lookup dictionary from `_extract_properties`.
* **Process**:
    1.  Initializes an empty dictionary.
    2.  Iterates from sample 1 to 4, checking for a non-empty `Sample Name` field. The loop terminates if a sample name is not found.
    3.  Extracts all sample-specific data points (Weight, SnCl₂ Weight, filter weights) for each valid sample.
* **Output**: A nested dictionary of all valid samples and their data.

---
### `elabapi.calculate_times_sulfur_v3(extracted_data)`
* **Summary**: This function calculates the duration of each process step from the extracted timestamp strings.
* **Input**:
    * `extracted_data`: The dictionary from `extract_sulfur_v3`, which contains the timestamp strings in its `shared_data` section.
* **Process**:
    1.  Calls the helper function `_format_duration_hh_mm` for each pair of "Start" and "End" timestamps.
    2.  The helper parses the `YYYY-MM-DDTHH:MM` strings, calculates the time difference, and rounds it to the nearest minute.
* **Output**: A dictionary mapping the final time column headers to the calculated duration as an "hh:mm" string (e.g. `{'AVS N2 time': '01:32'}`).

---
### `elabapi.format_sulfur_v3(extracted_data)`
* **Summary**: This function takes the structured dictionary of raw data and transforms it into a flat, tabular format.
* **Input**:
    * `extracted_data`: The Python dictionary from `extract_sulfur_v3`.
* **Process**:
    1.  Creates a list of records (dictionaries).
    2.  For each sample, it creates a single flat record by combining the experiment's `shared_data` with the sample's specific data.
    3.  Converts the list of records into a pandas DataFrame.
* **Output**: A pandas DataFrame where each row corresponds to a sample.

---
### `elabapi.calculate_masses_sulfur_v3(sulfur_df)`
* **Summary**: This function calculates the net mass output for each extraction step.
* **Input**:
    * `sulfur_df`: The pandas DataFrame from `format_sulfur_v3`.
* **Process**:
    1.  Converts all raw weight columns to a numeric type, handling errors by coercing non-numeric values to `NaN`.
    2.  Calculates `AVS mass out`, `CRS mass out`, and `Sulfate mass out` via subtraction.
    3.  Drops the intermediate raw weight columns.
* **Output**: The pandas DataFrame with new calculated mass columns.

---
### `elabapi.append_process_times(sulfur_df, times_dict)`
* **Summary**: This function adds the calculated process time durations to the main DataFrame.
* **Input**:
    * `sulfur_df`: The DataFrame after mass calculations.
    * `times_dict`: The dictionary of calculated durations from `calculate_times_sulfur_v3`.
* **Process**:
    1.  Uses the `df.assign()` method to efficiently add each duration from the `times_dict` as a new column in the DataFrame. Pandas automatically broadcasts the single value to all rows.
* **Output**: The DataFrame with all calculated mass and time columns.

---
### `elabapi.finalize_dataframe_sulfur_v3(final_df)`
* **Summary**: This function formats the DataFrame to exactly match the final output specification.
* **Input**:
    * `final_df`: The DataFrame after all calculations and appends.
* **Process**:
    1.  **Renames Columns**: Renames columns to match the final specification (e.g., `'Sample Name'` to `'Sample ID'`, `'modified_at'` to `'Extraction complete date'`).
    2.  **Reorders Columns**: Creates a list with the exact final column order and re-indexes the DataFrame to match it. It gracefully handles any columns that might be missing from the data.
* **Output**: The final pandas DataFrame, ready to be saved.

---
### `elabapi.save_to_excel(df, output_path, backup_dir)`
* **Summary**: Saves the final DataFrame to an Excel file, with robust backup and validation features.
* **Inputs**:
    * `df`: The final, formatted DataFrame to save.
    * `output_path`: The destination file path.
    * `backup_dir`: An optional path to a directory for storing backups.
* **Process**:
    1.  Raises a `ValueError` if the input DataFrame is empty.
    2.  If `output_path` exists and `backup_dir` is specified, it creates a timestamped backup of the original file in the backup directory.
    3.  Appends the new data to the existing file or creates a new file if one doesn't exist.
    4.  Calls the helper `_validate_excel_save` to read the data back from the file and verify it was written correctly.
* **Output**: None.
"""