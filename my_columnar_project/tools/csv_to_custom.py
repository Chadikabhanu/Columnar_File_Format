import csv
import sys
import os

# Add parent directory to path to import src modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.writer import ColumnarWriter
from src.constants import TYPE_INT, TYPE_STRING

def convert(csv_path, output_path):
    print(f"Reading {csv_path}...")
    
    if not os.path.exists(csv_path):
        print(f"Error: File '{csv_path}' not found.")
        return

    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        
    if not rows:
        print("Error: CSV is empty.")
        return

    writer = ColumnarWriter(output_path)
    headers = reader.fieldnames
    
    for col_name in headers:
        col_data = [row[col_name] for row in rows]
        
        try:
            # Check first non-empty value
            sample = next((x for x in col_data if x), "0")
            int(sample)
            typed_data = [int(x) if x else 0 for x in col_data]
            dtype = TYPE_INT
            print(f"  [+] Column '{col_name}': Detected INT")
        except ValueError:
            typed_data = col_data
            dtype = TYPE_STRING
            print(f"  [+] Column '{col_name}': Detected STRING")
            
        writer.add_column(col_name, typed_data, dtype)
        
    writer.write()
    print(f" Successfully wrote {output_path}")

# THIS BLOCK IS CRITICAL - DO NOT SKIP
if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python tools/csv_to_custom.py <input.csv> <output.myco>")
    else:
        convert(sys.argv[1], sys.argv[2])