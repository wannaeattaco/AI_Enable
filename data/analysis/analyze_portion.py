import os
import glob
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

def plot_gantt_chart(data_dir, time_period, column_name):
    """
    This function creates a Gantt chart to visualize the availability of time series data
    for a specific column and time period.
    """
    file_list = glob.glob(os.path.join(data_dir, 'caf_sensors', time_period, '*.txt'))
    file_list.sort()

    fig, ax = plt.subplots(figsize=(20, 10))
    y_labels = []
    y_ticks = []

    for i, file_path in enumerate(file_list):
        station_name = os.path.basename(file_path).replace('.txt', '')
        y_labels.append(station_name)
        y_ticks.append(i * 10)

        try:
            df = pd.read_csv(file_path, sep=r'\s+', header=0, on_bad_lines='skip')
            
            if time_period == 'Daily':
                df['Date'] = pd.to_datetime(df['Date'])
                df = df.set_index('Date')
                df = df.asfreq('D')
            elif time_period == 'Hourly':
                df = df.drop_duplicates(subset=['Date', 'Time'])
                df['Date'] = pd.to_datetime(df['Date'] + ' ' + df['Time'])
                df = df.set_index('Date')
                df = df.asfreq('H')

            if column_name in df.columns:
                # Find contiguous blocks of valid and missing data
                df['missing'] = df[column_name].isnull()

                # Find changes in missing status
                df['change'] = df['missing'].ne(df['missing'].shift())
                # Cumulative sum to identify blocks
                df['block'] = df['change'].cumsum()

                # Group by blocks and find start and end dates
                blocks = df.groupby('block')

                for _, block_df in blocks:
                    start_date = block_df.index[0]
                    end_date = block_df.index[-1]
                    is_missing = block_df['missing'].iloc[0]

                    color = 'red' if is_missing else 'green'
                    ax.broken_barh([(start_date, end_date - start_date)], (i * 10 - 4, 8), facecolors=color)
            else:
                print(f"Column '{column_name}' not found in file {file_path}")

        except Exception as e:
            print(f"Error processing file {file_path}: {e}")

    ax.set_yticks(y_ticks)
    ax.set_yticklabels(y_labels)
    ax.set_xlabel('Time')
    ax.set_ylabel('Station')
    ax.set_title(f'Data Availability for {column_name} ({time_period})')
    ax.grid(True)

    legend_elements = [Patch(facecolor='green', edgecolor='green', label='Available Data'),
                       Patch(facecolor='red', edgecolor='red', label='Missing Data')]
    ax.legend(handles=legend_elements, loc='upper right')

    plt.tight_layout()
    output_filename = f'gantt_chart_{time_period.lower()}_{column_name.lower()}.png'
    plt.savefig(output_filename)
    plt.close(fig)

if __name__ == '__main__':
    data_directory = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    columns_to_analyze = [
        'VW_30cm', 'VW_60cm', 'VW_90cm', 'VW_120cm', 'VW_150cm',
        'T_30cm', 'T_60cm', 'T_90cm', 'T_120cm', 'T_150cm'
    ]

    time_periods_to_analyze = ['Daily', 'Hourly']

    for time_period in time_periods_to_analyze:
        for column in columns_to_analyze:
            print(f"Generating Gantt chart for {column} ({time_period})...")
            plot_gantt_chart(data_directory, time_period, column)