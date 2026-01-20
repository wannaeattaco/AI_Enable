import pandas as pd
import numpy as np
import glob
import os

def impute_and_save_file(file_path, out_base_dir):
    print(f"Processing file: {file_path}")

    if "Daily" in file_path:
        time_period = 'Daily'
        relativea_path_segment = "Daily"
    elif 'Hourly' in file_path:
        time_period = "Hourly"
        relativea_path_segment = "Hourly"
    else:
        print(f"Could not determin time period for {file_path}")
        return
    
    try:
        df = pd.read_csv(file_path, sep='\s+', header=0, on_bad_lines="skip")
        if time_period == "Daily":
            df['Date'] = pd.to_datetime(df["Date"])
            df = df.set_index("Date")
            df = df.asfreq('D')
        elif time_period == "Hourly":
            df = df.drop_duplicates(subset=['Date', 'Time'])
            df['datetime'] = pd.to_datetime(df['Date'] + ' ' + df['Time'])
            df = df.set_index('datetime')
            ddf = df.asfreq('H')
            df = df.drop(columns=['Date', 'Time'], errors='ignore')

            df_imputed = df.interpolate(method='time')
            df_imputed = df_imputed.fillna(method='ffill')  # forward fill
            df_imputed = df_imputed.fillna(method='bfill')  # backward fill

            file_name = os.path.basename(file_path)
            output_subdir = os.path.join(output_base_dir, relativea_path_segment)
            os.makedirs(output_subdir, exist_ok=True)
            output_file_path = os.path.join(output_subdir, file_name)

            if time_period == 'Hourly':
                df_imputed['Date'] = df_imputed.index.strftime('%m/%d/%Y')
                df_imputed['Time'] = df_imputed.index.strftime('%H:%M')
                df_imputed = df_imputed.reset_index(drop=True)
                cols = df_imputed.columns.tolist()
                
                if 'Location' not in cols:
                    df_imputed['Location'] = os.path.basename(file_path).split('.')[0]
                    cols.insert(0, cols.pop(cols.index('Location')))
                    cols.insert(1, cols.pop(cols.index('Date')))
                    cols.insert(2, cols.pop(cols.index('Time')))
                    df_imputed = df_imputed[cols]
                    
                df_imputed.to_csv(output_file_path, sep='\t', na_rep='NA', index=False)
            else:
                df_imputed.to_csv(output_file_path, sep='\t', na_rep='NA')

            print(f"Successfully imputed and saved to: {output_file_path}")

    except Exception as e:
        print(f"Error processing {file_path}: {e}")

if __name__ == "__main__":
    # Get the absolute path to the 'caf_sensors' directory
    current_script_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.dirname(current_script_dir) # This goes from 'analysis' to 'data'
    caf_sensors_dir = os.path.join(data_dir, 'caf_sensors')

    # Define the new output directory for interpolated files
    caf_sensors_interpolation_dir = os.path.join(data_dir, 'caf_sensors_interpolation')
    os.makedirs(caf_sensors_interpolation_dir, exist_ok=True) # Create the base output directory

    if not os.path.exists(caf_sensors_dir):
        print(f"Error: Source directory not found: {caf_sensors_dir}")
        print("Please ensure 'caf_sensors' is located one level up from the 'analysis' directory.")
    else:
        # Find all .txt files recursively in the caf_sensors directory
        all_sensor_files = glob.glob(os.path.join(caf_sensors_dir, '**', '*.txt'), recursive=True)

        if not all_sensor_files:
            print(f"No .txt files found in {caf_sensors_dir} or its subdirectories.")
        else:
            print(f"Found {len(all_sensor_files)} sensor data files to process.")
            for sensor_file in all_sensor_files:
                impute_and_save_file(sensor_file, caf_sensors_interpolation_dir)
            
            print("\nAll specified sensor files processed.")