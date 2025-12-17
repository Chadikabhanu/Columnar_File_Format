import csv
import sys
import os

# Add the project root to python path so we can import 'src'
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.reader import ColumnarReader

def convert(input_path, csv_path):
    print(f"Loading binary file: {input_path}...")
    
    try:
        reader = ColumnarReader(input_path)
    except FileNotFoundError:
        print(f"Error: The file '{input_path}' was not found.")
        return
    
    # 1. Read ALL columns from the binary file into memory
    all_data = {}
    headers = list(reader.columns.keys())
    
    print(f"  Found columns: {headers}")
    
    for col in headers:
        all_data[col] = reader.read_column(col)
        
    reader.close()
    
    # 2. Write back to CSV (Transpose Columns -> Rows)
    row_count = reader.row_count
    print(f"  Reconstructing {row_count} rows...")
    
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(headers) # Write the header row
        
        for i in range(row_count):
            # Construct the row by grabbing the i-th item from every column list
            row = [all_data[col][i] for col in headers]
            writer.writerow(row)
            
    print(f"✅ Successfully restored data to {csv_path}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python tools/custom_to_csv.py <input.myco> <output.csv>")
    else:
        convert(sys.argv[1], sys.argv[2])