# src/writer.py
import struct
import zlib
from .constants import *

class ColumnarWriter:
    def __init__(self, filepath):
        self.filepath = filepath
        self.columns = []  
        self.row_count = 0

    def add_column(self, name, data, dtype):
        """
        Staging Area: We don't write immediately. We collect all columns 
        in memory first to ensure row counts match.
        """
        if self.row_count == 0:
            self.row_count = len(data)
        elif len(data) != self.row_count:
            raise ValueError(f"Column {name} length mismatch. Expected {self.row_count}, got {len(data)}")
        
        self.columns.append({'name': name, 'type': dtype, 'data': data})

    def _pack_int_column(self, data):
        """Packs a list of integers into bytes."""
        # '<' = Little Endian, 'i' = signed 4-byte integer
        # We create a format string like '<100i' for 100 integers
        return struct.pack(f'<{len(data)}i', *data)

    def _pack_string_column(self, data):
        """
        Packs strings using the Offset approach:
        [Offsets Array] + [Blob of Characters]
        """
        encoded_values = [s.encode('utf-8') for s in data]
        
        # Create the blob of bytes (all strings smashed together)
        blob = b''.join(encoded_values)
        
        # Calculate offsets (where each string ends in the blob)
        offsets = []
        current_pos = 0
        for b in encoded_values:
            current_pos += len(b)
            offsets.append(current_pos)
            
        # Pack the offsets as integers
        packed_offsets = struct.pack(f'<{len(offsets)}I', *offsets)
        
        # Return combined binary block
        return packed_offsets + blob

    def write(self):
        """The Main Event: Writing the file to disk."""
        with open(self.filepath, 'wb') as f:
            # --- SECTION 1: GLOBAL HEADER ---
            f.write(MAGIC_NUMBER)
            f.write(struct.pack(FMT_U32, self.row_count))
            f.write(struct.pack(FMT_U16, len(self.columns)))
            
            # --- SECTION 2: COLUMN METADATA (Placeholder) ---
            # We don't know the file offsets yet because we haven't written the data.
            # We will save this position to come back later.
            metadata_start_pos = f.tell()
            
            for col in self.columns:
                name_bytes = col['name'].encode('ascii')
                f.write(struct.pack(FMT_U16, len(name_bytes))) # Name Len
                f.write(name_bytes)                            # Name
                f.write(struct.pack('B', col['type']))         # Type
                
                # Write Zeros for now (Offset, CompSize, UncompSize)
                f.write(struct.pack(FMT_U32, 0)) 
                f.write(struct.pack(FMT_U32, 0)) 
                f.write(struct.pack(FMT_U32, 0)) 

            # --- SECTION 3: DATA BLOCKS ---
            # We will track the real metadata here as we write
            real_metadata = []
            
            for col in self.columns:
                # 1. Serialize (Convert to bytes)
                if col['type'] == TYPE_INT:
                    raw_bytes = self._pack_int_column(col['data'])
                elif col['type'] == TYPE_STRING:
                    raw_bytes = self._pack_string_column(col['data'])
                
                # 2. Compress
                uncompressed_size = len(raw_bytes)
                compressed_bytes = zlib.compress(raw_bytes)
                compressed_size = len(compressed_bytes)
                
                # 3. Write and record position
                current_offset = f.tell()
                f.write(compressed_bytes)
                
                real_metadata.append({
                    'offset': current_offset,
                    'comp_size': compressed_size,
                    'uncomp_size': uncompressed_size
                })

            # --- SECTION 4: BACKFILL METADATA ---
            # Jump back to the metadata section
            f.seek(metadata_start_pos)
            
            for i, col in enumerate(self.columns):
                name_bytes = col['name'].encode('ascii')
                
                # Skip over NameLen, Name, and Type (we already wrote these)
                # 2 bytes (len) + name length + 1 byte (type)
                seek_distance = 2 + len(name_bytes) + 1
                f.seek(seek_distance, 1) # 1 means 'seek relative to current position'
                
                # Now overwrite the zeros with real values
                meta = real_metadata[i]
                f.write(struct.pack(FMT_U32, meta['offset']))
                f.write(struct.pack(FMT_U32, meta['comp_size']))
                f.write(struct.pack(FMT_U32, meta['uncomp_size']))
                
        print(f" Successfully wrote {self.filepath}")