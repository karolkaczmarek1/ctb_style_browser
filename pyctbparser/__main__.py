# Zawartość pliku parser_ctb.py (Wersja 8 - Przepisana od nowa)

import json
import os
import sys
import re

from .parser import decompress_ctb

def parse_ctb_file(ctb_path: str) -> dict:
    """
    Kompletny parser plików .ctb, który dekompresuje, a następnie
    analizuje całą zawartość tekstową (ustawienia, tabele, style) do formatu JSON.
    """

    # --- Funkcje pomocnicze ---
    def find_top_level_value(pattern, text, value_type=None): # value_type is no longer used
        match = re.search(pattern, text, re.MULTILINE)
        if match:
            val = match.group(1).strip()
            if val.startswith('"') and val.endswith('"'):
                return val[1:-1]
            return val
        return None

    def parse_key_value_block(block_name, content, key_type=int, value_type=None): # value_type is no longer used
        """Parsuje bloki w formacie { klucz=wartość }, zachowując wartości jako stringi."""
        table = {}
        pattern = re.compile(r'{}\s*\{{([^}}]*)'.format(block_name))
        match = pattern.search(content)
        if not match:
            return table

        block_content = match.group(1)
        item_pattern = re.compile(r'(\S+)\s*=\s*"?([^"\n]*)')
        for item_match in item_pattern.finditer(block_content):
            try:
                key = key_type(item_match.group(1))
                value = item_match.group(2).strip()
                table[key] = value
            except (ValueError, IndexError):
                continue
        return table

    def _parse_plot_styles(plot_style_content: str) -> dict:
        """
        Parsuje blok stylów do słownika, gdzie kluczem jest indeks stylu.
        """
        all_styles = {}
        # Używamy re.DOTALL, aby `.` pasowało również do nowych linii wewnątrz bloku stylu
        style_matches = re.finditer(r'(\d+)\s*\{([\s\S]*?)\s*\}', plot_style_content)

        for match in style_matches:
            index_str, block_content = match.groups()
            index = int(index_str)
            if 0 <= index < 256:
                properties = _parse_single_style_properties(block_content)
                all_styles[str(index)] = properties
        return all_styles

    def _parse_single_style_properties(block_content: str) -> dict:
        """
        Parsuje pojedynczy blok stylu, wyodrębniając wszystkie właściwości
        jako surowe stringi, aby zapewnić 100% zgodność.
        """
        properties = {}
        # Ta regex pasuje do klucza i wartości, aż do końca linii
        prop_pattern = re.compile(r'^\s*([a-zA-Z_]+)=(.*)', re.MULTILINE)

        for match in prop_pattern.finditer(block_content):
            key = match.group(1)
            value = match.group(2).strip()
            # Usuń cudzysłowy, jeśli istnieją na początku wartości
            if value.startswith('"'):
                value = value[1:]
            properties[key] = value
        return properties

    # --- Główna Logika Parsowania ---
    if not os.path.exists(ctb_path):
        return {"error": f"Plik nie istnieje: {ctb_path}"}

    try:
        decompressed_bytes = decompress_ctb(ctb_path)
        content = decompressed_bytes.decode('utf-8', errors='ignore')
    except Exception as e:
        return {"error": f"Nie udało się zdekompresować pliku: {e}"}

    # 1. Parsuj Ustawienia Główne
    settings = {
        "apply_factor": find_top_level_value(r'^apply_factor=(.*)', content),
        "description": find_top_level_value(r'^description="(.*)"', content),
        "aci_table_available": find_top_level_value(r'^aci_table_available=(.*)', content),
        "scale_factor": find_top_level_value(r'^scale_factor=(.*)', content),
        "custom_lineweight_display_units": find_top_level_value(r'^custom_lineweight_display_units=(.*)', content)
    }

    # 2. Parsuj Tabele
    aci_table = parse_key_value_block('aci_table', content)
    custom_lineweight_table = parse_key_value_block('custom_lineweight_table', content)

    # 3. Parsuj Style (plot_style)
    plot_style_match = re.search(r'plot_style\s*\{([\s\S]*)\s*\}\s*custom_lineweight_table', content)
    if not plot_style_match:
        return {"error": "Nie udało się wyizolować bloku 'plot_style'."}
    plot_style_content = plot_style_match.group(1)
    # Usunięto przekazywanie `custom_lineweight_table`
    plot_styles = _parse_plot_styles(plot_style_content)

    # 4. Złóż ostateczny słownik
    final_data = {
        "fileName": os.path.basename(ctb_path),
        "settings": settings,
        "aci_table": aci_table,
        "plot_style": plot_styles,
        "custom_lineweight_table": custom_lineweight_table
    }

    return final_data

def main():
    # Uruchamiany z głównego folderu jako `python -m pyctbparser`
    base_dir = os.getcwd()

    # Domyślne ścieżki
    default_input = os.path.join(base_dir, "tests", "test_data.ctb")
    default_output = os.path.join(base_dir, "parser_output_final.json")

    # Umożliwienie nadpisania ścieżek z linii komend
    input_ctb = sys.argv[1] if len(sys.argv) > 1 else default_input
    output_json = sys.argv[2] if len(sys.argv) > 2 else default_output

    if not os.path.exists(input_ctb):
        print(f"Błąd: Plik testowy nie istnieje: {input_ctb}")
        return

    print(f"Uruchamianie kompleksowego parsera dla pliku: {input_ctb}")
    parsed_data = parse_ctb_file(input_ctb)

    if "error" in parsed_data:
        print(f"Wystąpił błąd: {parsed_data['error']}")
    else:
        with open(output_json, 'w', encoding='utf-8') as f:
            json.dump(parsed_data, f, indent=2, ensure_ascii=False)
        print(f"✅ Poprawny, kompletny plik JSON został wygenerowany: {output_json}")

if __name__ == "__main__":
    main()
