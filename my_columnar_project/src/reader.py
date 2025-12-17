# src/reader.py
import struct
import zlib
from .constants import *

class ColumnarReader:
    def __init__(self, filepath):
        self.filepath = filepath
        self.file = open(self.filepath, 'rb')
        self.columns = {} 
        self.row_count = 0
        self._read_header()

    def _read_header(self):
        # 1. Validate Magic Number
        magic = self.file.read(4)
        if magic != MAGIC_NUMBER:
            raise ValueError("Invalid file format: Magic bytes do not match.")
            
        # 2. Read Global Header
        self.row_count = struct.unpack(FMT_U32, self.file.read(4))[0]
        num_cols = struct.unpack(FMT_U16, self.file.read(2))[0]
        
        # 3. Parse Metadata (The Directory)
        for _ in range(num_cols):
            # Read Name
            name_len = struct.unpack(FMT_U16, self.file.read(2))[0]
            name = self.file.read(name_len).decode('ascii')
            
            # Read Properties
            dtype = struct.unpack('B', self.file.read(1))[0]
            offset = struct.unpack(FMT_U32, self.file.read(4))[0]
            comp_size = struct.unpack(FMT_U32, self.file.read(4))[0]
            uncomp_size = struct.unpack(FMT_U32, self.file.read(4))[0]
            
            # Store in memory for quick lookup later
            self.columns[name] = {
                'type': dtype,
                'offset': offset,
                'comp_size': comp_size,
                'uncomp_size': uncomp_size
            }

    def read_column(self, col_name):
        """The Selective Read: Jumps straight to the data."""
        if col_name not in self.columns:
            raise ValueError(f"Column {col_name} not found")
            
        meta = self.columns[col_name]
        
        # JUMP
        self.file.seek(meta['offset'])
        # READ
        compressed_data = self.file.read(meta['comp_size'])
        # DECOMPRESS
        raw_data = zlib.decompress(compressed_data)
        
        # UNPACK
        if meta['type'] == TYPE_INT:
            count = meta['uncomp_size'] // 4
            return list(struct.unpack(f'<{count}i', raw_data))
            
        elif meta['type'] == TYPE_STRING:
            # Reconstruct strings from Offsets + Blob
            count = self.row_count
            offsets_bytes_len = count * 4
            
            offsets_raw = raw_data[:offsets_bytes_len]
            blob = raw_data[offsets_bytes_len:]
            
            offsets = struct.unpack(f'<{count}I', offsets_raw)
            
            strings = []
            start = 0
            for end in offsets:
                strings.append(blob[start:end].decode('utf-8'))
                start = end
            return strings

    def close(self):
        self.file.close()