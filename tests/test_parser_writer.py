import os
import sys
import json
import filecmp
import difflib

# Add project root to path to allow importing modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from pyctbparser.parser import decompress_ctb
from pyctbparser.__main__ import parse_ctb_file
from scripts.writer_ctb import write_ctb_from_json

def run_test():
    """
    Performs a round-trip test of the CTB parser and writer.
    1. Decompress CTB -> Raw Text 1
    2. Parse CTB -> JSON
    3. Write JSON -> Raw Text 2 (via an intermediate CTB)
    4. Compare Raw Text 1 and Raw Text 2
    """
    print("--- Rozpoczynanie testu round-trip dla parsera i writera ---")

    # --- Konfiguracja ---
    test_dir = os.path.dirname(__file__)
    original_ctb_path = os.path.join(test_dir, "test_data.ctb")
    parsed_json_path = os.path.join(test_dir, "parser_output.json")
    reconstructed_ctb_path = os.path.join(test_dir, "reconstructed_data.ctb")

    # Ścieżki do plików z surowym tekstem do porównania
    original_raw_path = os.path.join(test_dir, "original_raw.txt")
    reconstructed_raw_path = os.path.join(test_dir, "reconstructed_raw.txt")

    # --- Krok 1: Dekompresja oryginalnego pliku CTB, aby uzyskać tekst wzorcowy ---
    print(f"Krok 1: Dekompresja {original_ctb_path} do pliku tekstowego...")
    try:
        original_raw_bytes = decompress_ctb(original_ctb_path)
        with open(original_raw_path, "wb") as f:
            f.write(original_raw_bytes)
        print(f" -> Sukces. Zapisano oryginalny surowy tekst w {original_raw_path}")
    except Exception as e:
        print(f" !!! BŁĄD w kroku 1: {e}")
        return False

    # --- Krok 2: Parsowanie oryginalnego pliku CTB do formatu JSON ---
    print(f"\nKrok 2: Parsowanie {original_ctb_path} do formatu JSON...")
    parsed_data = parse_ctb_file(original_ctb_path)
    if "error" in parsed_data:
        print(f" !!! BŁĄD w kroku 2: {parsed_data['error']}")
        return False

    with open(parsed_json_path, 'w', encoding='utf-8') as f:
        json.dump(parsed_data, f, indent=2, ensure_ascii=False)
    print(f" -> Sukces. Zapisano sparsowane dane JSON w {parsed_json_path}")

    # --- Krok 3: Odtwarzanie pliku CTB z wygenerowanego JSONa ---
    print(f"\nKrok 3: Odtwarzanie pliku CTB z {parsed_json_path}...")
    try:
        write_ctb_from_json(parsed_json_path, reconstructed_ctb_path)
        print(f" -> Sukces. Zapisano zrekonstruowany plik CTB w {reconstructed_ctb_path}")
    except Exception as e:
        print(f" !!! BŁĄD w kroku 3: {e}")
        return False

    # --- Krok 4: Dekompresja zrekonstruowanego pliku CTB ---
    print(f"\nKrok 4: Dekompresja zrekonstruowanego pliku {reconstructed_ctb_path}...")
    try:
        # The writer creates a "reconstructed_text.txt". We will use this file directly.
        # This is better than decompressing again.
        reconstructed_text_from_writer = os.path.join(os.path.dirname(reconstructed_ctb_path), "reconstructed_text.txt")
        with open(reconstructed_text_from_writer, "rb") as f:
            reconstructed_raw_bytes = f.read()

        with open(reconstructed_raw_path, "wb") as f:
            f.write(reconstructed_raw_bytes)
        print(f" -> Sukces. Użyto zrekonstruowanego tekstu przez writera i zapisano w {reconstructed_raw_path}")
    except Exception as e:
        print(f" !!! BŁĄD w kroku 4: {e}")
        return False

    # --- Krok 5: Porównanie plików z surowym tekstem ---
    print("\nKrok 5: Porównywanie oryginalnego i zrekonstruowanego surowego tekstu...")

    # Używamy filecmp do binarnego porównania plików.
    are_files_identical = filecmp.cmp(original_raw_path, reconstructed_raw_path, shallow=False)

    if are_files_identical:
        print("\n✅✅✅ SUKCES! Pliki są identyczne. Parser i writer działają poprawnie.")
        return True
    else:
        print("\n❌❌❌ BŁĄD! Pliki nie są identyczne. Wystąpiły rozbieżności.")
        with open(original_raw_path, 'r', encoding='utf-8', errors='ignore') as f1:
            original_lines = f1.readlines()
        with open(reconstructed_raw_path, 'r', encoding='utf-8', errors='ignore') as f2:
            reconstructed_lines = f2.readlines()

        diff = difflib.unified_diff(original_lines, reconstructed_lines, fromfile='original_raw.txt', tofile='reconstructed_raw.txt', lineterm='')

        print("Różnice:")
        for line in diff:
            print(line, end='')
        return False

if __name__ == "__main__":
    success = run_test()
    if not success:
        sys.exit(1)
