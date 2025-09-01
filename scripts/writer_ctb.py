# Zawartość pliku writer_ctb.py (Wersja 7 - Precyzyjna)

import json
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from pyctbparser.parser import compress_ctb

def write_ctb_from_json(json_path: str, output_ctb_path: str):
    """
    Wczytuje pełne dane z pliku JSON i odtwarza format tekstowy,
    a następnie kompresuje go do binarnego pliku .ctb,
    zachowując 1:1 formatowanie oryginału.
    """
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    text_parts = []

    # --- Ustawienia Główne ---
    settings = data.get("settings", {})
    description = settings.get("description")
    text_parts.append(f'description="{description if description is not None else ""}')
    text_parts.append(f'aci_table_available={settings.get("aci_table_available", "TRUE")}')
    text_parts.append(f'scale_factor={settings.get("scale_factor", "1.0")}')
    text_parts.append(f'apply_factor={settings.get("apply_factor", "FALSE")}')
    text_parts.append(f'custom_lineweight_display_units={settings.get("custom_lineweight_display_units", "0")}')

    # --- ACI Table ---
    aci_table = data.get("aci_table", {})
    text_parts.append('aci_table{')
    for key in sorted(aci_table.keys(), key=int):
        text_parts.append(f' {key}="{aci_table[key]}')
    text_parts.append('}')

    # --- Plot Styles ---
    plot_styles = data.get("plot_style", {})
    text_parts.append('plot_style{')
    for style_index, style_props in sorted(plot_styles.items(), key=lambda item: int(item[0])):
        text_parts.append(f' {style_index}{{')

        prop_order = [
            'name', 'localized_name', 'description', 'color', 'mode_color',
            'color_policy', 'physical_pen_number', 'virtual_pen_number',
            'screen', 'linepattern_size', 'linetype', 'adaptive_linetype',
            'lineweight', 'fill_style', 'end_style', 'join_style'
        ]

        for key in prop_order:
            if key in style_props:
                value = style_props[key]
                if value is None: continue

                if key in ['name', 'localized_name']:
                    text_parts.append(f'  {key}="{value}')
                elif key == 'description':
                    text_parts.append(f'  description="')
                else:
                    text_parts.append(f'  {key}={value}')

        text_parts.append(' }')
    text_parts.append('}')

    # --- Custom Lineweight Table ---
    custom_lineweight_table = data.get("custom_lineweight_table", {})
    text_parts.append('custom_lineweight_table{')
    for key in sorted(custom_lineweight_table.keys(), key=int):
        value = custom_lineweight_table[key]
        text_parts.append(f' {key}={value}')
    text_parts.append('}')

    reconstructed_text = "\n".join(text_parts) + "\n"

    text_file_path = os.path.join(os.path.dirname(output_ctb_path), "reconstructed_text.txt")
    with open(text_file_path, 'w', encoding='utf-8') as f:
        f.write(reconstructed_text)

    compress_ctb(reconstructed_text.encode('utf-8'), output_ctb_path)

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    base_dir = os.path.abspath(os.path.join(script_dir, '..'))
    input_json = os.path.join(base_dir, "parser_output_final.json")
    output_ctb = os.path.join(base_dir, "test_data_from_json.ctb")
    if len(sys.argv) > 2:
        input_json = sys.argv[1]
        output_ctb = sys.argv[2]
    elif len(sys.argv) > 1:
        input_json = sys.argv[1]
    if not os.path.exists(input_json):
        print(f"Błąd: Plik wejściowy JSON nie istnieje: {input_json}")
        return
    write_ctb_from_json(input_json, output_ctb)

if __name__ == "__main__":
    main()
