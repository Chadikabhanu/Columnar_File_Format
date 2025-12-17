import csv
import sys
import os

# Add parent directory to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.reader import ColumnarReader

def convert(input_path, csv_path):
    print(f"Loading binary file: {input_path}...")
    
    if not os.path.exists(input_path):
        print(f"Error: File '{input_path}' not found.")
        return

    reader = ColumnarReader(input_path)
    
    # 1. Read ALL columns
    all_data = {}
    headers = list(reader.columns.keys())
    
    print(f"  Found columns: {headers}")
    
    for col in headers:
        all_data[col] = reader.read_column(col)
        
    reader.close()
    
    # 2. Write back to CSV
    row_count = reader.row_count
    
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        
        for i in range(row_count):
            row = [all_data[col][i] for col in headers]
            writer.writerow(row)
            
    print(f"[SUCCESS] Restored data to {csv_path}")

# THIS BLOCK MUST BE HERE FOR THE SCRIPT TO RUN
if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python tools/custom_to_csv.py <input.myco> <output.csv>")
    else:
        convert(sys.argv[1], sys.argv[2])