\# MYCO: Custom Columnar File Format



\## Overview

MYCO is a custom binary file format designed from scratch to demonstrate the internal mechanics of columnar storage systems like Apache Parquet and ORC. 



Unlike row-based formats (CSV), MYCO stores data column-by-column, allowing for \*\*selective reads\*\*. This means the reader can extract a single column from a massive dataset without scanning the entire file, resulting in significant performance gains for analytical queries.



\## Features

\* \*\*Column-Oriented Storage:\*\* Data is transposed and stored in contiguous column blocks.

\* \*\*Binary Serialization:\*\* Efficient binary packing of Integers (Int32) and Strings (UTF-8).

\* \*\*Compression:\*\* Each column block is independently compressed using `zlib`.

\* \*\*Selective Reading:\*\* The file header contains offset metadata, allowing the reader to `seek()` directly to specific columns.

\* \*\*Type Inference:\*\* The writer automatically detects if a CSV column contains Integers or Strings.



\## Project Structure

```text

my\_columnar\_project/

├── SPEC.md              # Technical Binary Specification

├── README.md            # Project Documentation

├── src/                 # Core Library

│   ├── writer.py        # Serializer \& Compressor

│   ├── reader.py        # Parser \& Decompressor

│   └── constants.py     # Shared Byte Definitions

├── tools/               # Command Line Tools

│   ├── csv\_to\_custom.py # Converter: CSV -> MYCO

│   └── custom\_to\_csv.py # Converter: MYCO -> CSV

└── data/                # Test Data

&nbsp;   └── test.csv         # Sample Input

