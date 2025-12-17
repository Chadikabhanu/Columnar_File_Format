\# MYCO Columnar File Format Specification (v1.0)



\## 1. Overview

The MYCO format is a binary, columnar, compressed file format designed for read-heavy analytical workloads. It supports selective column reading by storing file offsets in the header.



\*\*Byte Order:\*\* Little Endian (`<` in Python `struct`)

\*\*String Encoding:\*\* UTF-8

\*\*Compression:\*\* Zlib (Default level)



---



\## 2. File Structure

The file consists of three sequential sections:

1\.  \*\*File Header:\*\* Magic bytes and global counts.

2\.  \*\*Column Directory:\*\* Metadata for every column (schema \& location).

3\.  \*\*Data Body:\*\* The actual compressed binary data blocks.



---



\## 3. Byte Layout



\### A. File Header (Fixed Size: 10 Bytes)

| Offset | Size (Bytes) | Type       | Name          | Description                                      |

|:-------|:-------------|:-----------|:--------------|:-------------------------------------------------|

| 0      | 4            | char\[4]    | Magic Number  | Fixed signature: `b'MYCO'`                       |

| 4      | 4            | uint32     | Total Rows    | Total number of records in the file.             |

| 8      | 2            | uint16     | Total Columns | Number of columns (N). Used to parse the Directory.|



\### B. Column Directory

This section repeats \*\*N\*\* times (once for each column defined in "Total Columns").



| Size (Bytes) | Type       | Name              | Description                                      |

|:-------------|:-----------|:------------------|:-------------------------------------------------|

| 2            | uint16     | Name Length       | Length of the column name string (L).            |

| L            | char\[L]    | Column Name       | The column name in ASCII/UTF-8.                  |

| 1            | uint8      | Data Type         | Enum: `1`=INT, `2`=STRING.                       |

| 4            | uint32     | File Offset       | \*\*CRITICAL\*\*: The exact byte index where data begins.|

| 4            | uint32     | Compressed Size   | How many bytes to read from disk.                |

| 4            | uint32     | Uncompressed Size | How many bytes of memory to allocate for decompression.|



\### C. Data Blocks

After the directory, the file contains \*\*N\*\* blocks of data. The reader uses the `File Offset` from the directory to jump (seek) directly to these blocks.



\#### Type 1: Integer Data Block

\* \*\*Layout:\*\* A simple array of 32-bit integers (`<i`).

\* \*\*Compression:\*\* The byte array is zlib compressed.



\#### Type 2: String Data Block

Strings are variable length, so we cannot just pack them back-to-back without knowing where they end. We use a \*\*Length-Value\*\* split.



\* \*\*Part 1: Offsets (Header):\*\* An array of 32-bit integers (`<I`). Each integer represents the \*end position\* of a string in the blob.

\* \*\*Part 2: Blob (Body):\*\* All string characters concatenated into one massive byte string.

\* \*\*Compression:\*\* Part 1 and Part 2 are concatenated, then zlib compressed together.



---



\## 4. Data Type Enum

| Code | Type   | Python Struct | Description |

|:-----|:-------|:--------------|:------------|

| 1    | INT    | `<i`          | 32-bit Signed Integer |

| 2    | STRING | -             | Variable Length UTF-8 |

