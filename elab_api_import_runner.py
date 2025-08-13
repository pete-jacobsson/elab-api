"""
This runner script orchestrates the process of importing sulfur extraction data
from an elabFTW experiment, processing it, and saving it to an Excel file.

It is designed to be run from the command line and requires several arguments
to specify the target experiment and file paths.

The script calls a series of functions from the 'elab_api_import_functions.py'
module to perform the import and data manipulation steps. Each step is
wrapped in a try/except block to provide clear feedback and error handling.

Usage:
    python elab_api_import_runner.py --url <elab_instance_url> \
                                     --exp_id <experiment_id> \
                                     --token_file <path_to_token_file> \
                                     --output <path_to_output.xlsx>
"""

import argparse
import sys
from pathlib import Path

def main():
    """Main function to run the data import and processing pipeline."""
    parser = argparse.ArgumentParser(description="Import and process elabFTW sulfur extraction data.")
    parser.add_argument("--url", required=True, help="Base URL of the elabFTW instance.")
    parser.add_argument("--exp_id", required=True, type=int, help="ID of the experiment to import.")
    parser.add_argument("--token_file", required=True, type=Path, help="Path to the file containing the API token.")
    parser.add_argument("--output", required=True, type=Path, help="Path for the output Excel file.")
    parser.add_argument("--backup_dir", type=Path, help="Directory to store timestamped backups of the output file.")
    args = parser.parse_args()

    # --- 1. Import custom functions ---
    print("Step 1: Importing elab_api_import_functions...")
    try:
        import elab_api_import_functions as elabapi
        print(" -> Success!")
    except ModuleNotFoundError:
        print("\nFATAL ERROR: The 'elab_api_import_functions.py' file was not found.")
        print("Please ensure it is in the same directory as this runner script.")
        sys.exit(1)
    except Exception as e:
        print(f" -> An unexpected error occurred during import: {e}")
        sys.exit(1)

    # --- 2. Load API token ---
    print("\nStep 2: Loading API token...")
    try:
        with open(args.token_file, 'r') as f:
            token = f.read().strip()
        print(" -> Success!")
    except FileNotFoundError:
        print(f"\nFATAL ERROR: Token file not found at '{args.token_file}'")
        sys.exit(1)
    except Exception as e:
        print(f" -> ERROR reading token file: {e}")
        sys.exit(1)

    # --- 3. Import Experiment Data from API ---
    print("\nStep 3: Importing data from elabFTW API...")
    try:
        print(" -> Fetching main experiment data...")
        experiment_json = elabapi.import_sulfur_v3(token, args.url, args.exp_id)
        print(" -> Main data fetched successfully.")
    except Exception as e:
        print(f" -> ERROR during API import: {e}")
        sys.exit(1)

    # --- 4. Extract All Data from JSON ---
    print("\nStep 4: Extracting structured data from JSON...")
    try:
        print(" -> Extracting sample and shared data (including timestamps)...")
        extracted_data = elabapi.extract_sulfur_v3(experiment_json)
        print(" -> All data extracted successfully.")
    except Exception as e:
        print(f" -> ERROR during data extraction: {e}")
        sys.exit(1)

    # --- 5. Calculate Process Times ---
    print("\nStep 5: Calculating process time durations...")
    try:
        time_durations = elabapi.calculate_times_sulfur_v3(extracted_data)
        # print(f"Time durations extracted: {time_durations}")
        print(" -> Success!")
    except Exception as e:
        print(f" -> ERROR during time calculation: {e}")
        sys.exit(1)

    # --- 6. Format Data into DataFrame ---
    print("\nStep 6: Formatting data into DataFrame...")
    try:
        sulfur_df = elabapi.format_sulfur_v3(extracted_data)
        # print(f"Sulfur DF headings: {sulfur_df.columns}")
        print(" -> Success!")
    except Exception as e:
        print(f" -> ERROR during DataFrame formatting: {e}")
        sys.exit(1)

    # --- 7. Calculate Masses ---
    print("\nStep 7: Calculating mass outputs...")
    try:
        sulfur_df_masses = elabapi.calculate_masses_sulfur_v3(sulfur_df)
        # print(f"Sulfur DF mass headings: {sulfur_df_masses.columns}")        
        print(" -> Success!")
    except Exception as e:
        print(f" -> ERROR during mass calculation: {e}")
        sys.exit(1)

    # --- 8. Append Process Times to DataFrame ---
    print("\nStep 8: Appending process times to DataFrame...")
    try:
        unformatted_df = elabapi.append_process_times(sulfur_df_masses, time_durations)
        print(" -> Success!")
    except Exception as e:
        print(f" -> ERROR during time appending: {e}")
        sys.exit(1)

    # --- 9. Finalize DataFrame Format ---
    print("\nStep 9: Finalizing DataFrame format...")
    try:
        # This new step renames and reorders columns to match the final spec
        final_df = elabapi.finalize_dataframe_sulfur_v3(unformatted_df)
        print(f"Final DF mass headings: {final_df.columns}")
        print(" -> Success!")
    except Exception as e:
        print(f" -> ERROR during final formatting: {e}")
        sys.exit(1)

    # --- 10. Save to Excel ---
    print(f"\nStep 10: Saving final data to {args.output}...")
    try:
        # Pass the new backup directory argument to the function
        elabapi.save_to_excel(final_df, args.output, args.backup_dir)
    except Exception as e:
        print(f" -> ERROR during file save: {e}")
        sys.exit(1)
        
    print("\n--- Pipeline finished successfully! ---")

if __name__ == "__main__":
    main()