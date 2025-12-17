import csv
import sys
import os

# This adds the 'src' folder to Python's path so we can import our library
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.writer import ColumnarWriter
from src.constants import TYPE_INT, TYPE_STRING

def convert(csv_path, output_path):
    print(f"Reading {csv_path}...")
    
    # 1. Read the CSV data
    try:
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            headers = reader.fieldnames
    except FileNotFoundError:
        print(f"Error: The file '{csv_path}' was not found.")
        return
        
    if not rows:
        print("Error: CSV is empty.")
        return

    # 2. Initialize the Writer
    writer = ColumnarWriter(output_path)
    
    # 3. Process each column
    for col_name in headers:
        # Extract all values for this column
        col_data = [row[col_name] for row in rows]
        
        # --- Type Inference (Guessing if it's Int or String) ---
        try:
            # Check the first non-empty value
            sample = next((x for x in col_data if x), "0")
            int(sample) # Try converting to int
            
            # If successful, convert the whole list to integers
            typed_data = [int(x) if x else 0 for x in col_data]
            dtype = TYPE_INT
            print(f"  [+] Column '{col_name}': Detected INT")
            
        except ValueError:
            # If it fails, keep it as strings
            typed_data = col_data
            dtype = TYPE_STRING
            print(f"  [+] Column '{col_name}': Detected STRING")
            
        # Add to writer
        writer.add_column(col_name, typed_data, dtype)
        
    # 4. Save the binary file
    writer.write()

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python tools/csv_to_custom.py <input.csv> <output.myco>")
    else:
        convert(sys.argv[1], sys.argv[2])