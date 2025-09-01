# Zawartość pliku parser.py

import zlib
import struct
from typing import Optional, Union

def decompress_ctb(input_path: str, output_path: Optional[str] = None) -> Union[bytes, None]:
    # ... (ta funkcja pozostaje bez zmian)
    with open(input_path, 'rb') as f_in:
        header = f_in.read(60)
        if len(header) < 60:
            raise ValueError("Nieprawidłowy plik CTB: nagłówek jest zbyt krótki.")
        compressed_data = f_in.read()
    decompressed_data = zlib.decompress(compressed_data)
    if decompressed_data.endswith(b'\x00'):
        decompressed_data = decompressed_data[:-1]
    if output_path:
        with open(output_path, 'wb') as f_out:
            f_out.write(decompressed_data)
        return None
    else:
        return decompressed_data

def compress_ctb(input_data: bytes, output_path: str):
    """
    Kompresuje dane binarne (tekst) do formatu .ctb.

    Args:
        input_data: Dane do skompresowania jako obiekt bytes.
        output_path: Ścieżka do zapisu skompresowanego pliku .ctb.
    """
    # POPRAWKA: Funkcja operuje teraz na danych wejściowych, a nie na ścieżce do pliku
    uncompressed_data = input_data + b'\x00'

    uncompressed_size = len(uncompressed_data)

    compressed_data = zlib.compress(uncompressed_data)
    compressed_size = len(compressed_data)

    adler32_checksum = zlib.adler32(compressed_data)
    header_str = b"PIAFILEVERSION_2.0,CTBVER1,compress\r\npmzlibcodec"

    with open(output_path, 'wb') as f_out:
        f_out.write(header_str)
        f_out.write(struct.pack('<III', adler32_checksum, uncompressed_size, compressed_size))
        f_out.write(compressed_data)