# src/constants.py
import struct

# 1. The Magic Number (Signature)
# This identifies your file. If a file doesn't start with this, we reject it.
MAGIC_NUMBER = b'MYCO'

# 2. Data Type Mappings
# We use simple integers to represent types in the binary file.
TYPE_INT = 1
TYPE_STRING = 2

# 3. Struct Formats (Little Endian)
# These tell Python how to turn numbers into bytes.
# < = little endian (standard for file formats)
# I = unsigned int (4 bytes)
# H = unsigned short (2 bytes)
FMT_U32 = '<I'
FMT_U16 = '<H'