import os
import sys
import json
import shutil
import re
import hashlib
import ctypes
import string

# --- Helper Functions (from both scripts) ---

def get_base_path():
    """
    Returns the base path for resources, working for both script and .exe versions.
    The base path is the parent directory of the script's location.
    """
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        # Running from a PyInstaller bundle
        application_path = os.path.dirname(sys.executable)
    else:
        # Running as a regular .py script
        application_path = os.path.dirname(os.path.abspath(__file__))

    # The script is in 'scripts/', so the project root is one level up.
    return os.path.abspath(os.path.join(application_path, '..'))

def safe_input(prompt):
    """
    Wrapper for input() that checks if a console is available.
    Exits gracefully if run in a non-interactive environment.
    """
    if not sys.stdin or not sys.stdin.isatty():
        print(f"\nCRITICAL ERROR: This is an interactive script that requires a console.")
        print("It appears to be running in a non-interactive environment, so it cannot ask for user input.")
        print(f"The script was about to ask: '{prompt}'")
        print("\nPlease run this executable from a command prompt (cmd.exe or PowerShell).")
        # A short pause so the user might see the message if the window closes instantly.
        import time
        time.sleep(5)
        sys.exit(1)
    return input(prompt)

def sanitize_filename(name):
    """
    Removes forbidden characters from a filename/foldername and strips trailing spaces.
    """
    name = re.sub(r'[\<\>\:"/\\|?*]', '_', name)
    name = name.strip(' .')
    return name

def get_available_drives():
    """Detects all available drives in Windows with their labels."""
    drives = []
    bitmask = ctypes.windll.kernel32.GetLogicalDrives()
    for letter in string.ascii_uppercase:
        if bitmask & 1:
            drive_path = f"{letter}:\\"
            if os.path.exists(drive_path):
                volume_name_buffer = ctypes.create_unicode_buffer(1024)
                ctypes.windll.kernel32.GetVolumeInformationW(
                    ctypes.c_wchar_p(drive_path), volume_name_buffer,
                    ctypes.sizeof(volume_name_buffer), None, None, None, None, 0
                )
                drives.append({'letter': letter, 'label': volume_name_buffer.value})
        bitmask >>= 1
    return drives

def calculate_sha256(filepath):
    """Calculates the SHA-256 hash for a given file."""
    sha256_hash = hashlib.sha256()
    try:
        with open(filepath, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
            return sha256_hash.hexdigest()
    except IOError:
        print(f"Error reading file: {filepath}")
        return None

def is_valid_ctb_header(filepath):
    """Checks if the file has a valid AutoCAD plot style header."""
    try:
        with open(filepath, 'rb') as f:
            header = f.read(48)
            return b'PIAFILE' in header or b'CTB' in header
    except IOError:
        return False

# --- Main Logic Functions ---

def main_organizer(base_dir):
    """
    Scans selected drives for .ctb files and organizes them into the Resources directory.
    """
    print("\n" + "="*40)
    print("### KROK 1: ORGANIZACJA ZASOBÓW (SKANOWANIE) ###")
    print("="*40)

    # --- User Interaction ---
    available_drives = get_available_drives()
    if not available_drives:
        print("No available drives found.")
        return

    print("Available drives:")
    for drive in available_drives:
        print(f"  {drive['letter']}: ({drive['label'] or 'No Label'})")

    valid_drive_letters = [d['letter'] for d in available_drives]
    selected_drives = []

    while not selected_drives:
        raw_input = safe_input("\nEnter drive letters to scan (e.g., C or C,D): ")
        drive_inputs = [d.strip().upper() for d in raw_input.split(',') if d.strip()]
        if all(letter in valid_drive_letters for letter in drive_inputs):
            selected_drives = drive_inputs
        else:
            print("ERROR: Invalid drive letter provided. Please try again.")

    target_folder_name = ""
    while not target_folder_name:
        raw_name = safe_input("Enter a name for the resource folder to save styles in: ")
        clean_name = sanitize_filename(raw_name)
        if not clean_name:
            print("ERROR: Folder name is empty after sanitization.")
        else:
            if clean_name != raw_name:
                print(f"(INFO: Name was sanitized to: '{clean_name}')")
            target_folder_name = clean_name

    # --- Environment Setup ---
    target_dir = os.path.join(base_dir, "Resources", target_folder_name)
    print("\n--- Starting work ---")
    print(f"Selected drives: {', '.join(selected_drives)}")
    print(f"Target folder: {target_dir}")
    print(f"Project folder to exclude: {base_dir}")
    os.makedirs(target_dir, exist_ok=True)

    # --- Scanning ---
    processed_files_count = 0
    for drive_letter in selected_drives:
        drive_path = f"\\\\?\\{drive_letter}:\\"
        print(f"\nScanning drive: {drive_letter}:\\ (This may take a long time)...")

        try:
            for root, dirs, files in os.walk(drive_path, topdown=True):
                current_root_path = root
                if current_root_path.startswith('\\\\?\\'):
                    current_root_path = current_root_path[4:]

                if os.path.normcase(os.path.abspath(current_root_path)).startswith(os.path.normcase(os.path.abspath(base_dir))):
                    dirs[:] = []
                    files[:] = []
                    continue

                for filename in files:
                    if filename.lower().endswith('.ctb'):
                        original_path = os.path.join(root, filename)
                        print(f"\nFound: {original_path}")
                        processed_files_count += 1

                        if not is_valid_ctb_header(original_path):
                            print("-> Ignored (invalid header).")
                            continue

                        new_file_hash = calculate_sha256(original_path)
                        if not new_file_hash:
                            continue

                        style_name = sanitize_filename(os.path.splitext(filename)[0])
                        style_folder = os.path.join(target_dir, style_name)
                        os.makedirs(style_folder, exist_ok=True)

                        found_match = False
                        version_dirs = [d for d in os.listdir(style_folder) if os.path.isdir(os.path.join(style_folder, d))]
                        for version_index in version_dirs:
                            try:
                                with open(os.path.join(style_folder, version_index, 'verify.txt'), 'r', encoding='utf-8') as f:
                                    if new_file_hash == f.read().strip():
                                        path_file_path = os.path.join(style_folder, version_index, 'path.txt')
                                        with open(path_file_path, 'a', encoding='utf-8') as pf:
                                            pf.write(f"\n{original_path}")
                                        print("-> Duplicate found. Updated paths.")
                                        found_match = True
                                        break
                            except FileNotFoundError:
                                continue

                        if not found_match:
                            next_index = len(version_dirs)
                            new_version_dir = os.path.join(style_folder, str(next_index))
                            os.makedirs(new_version_dir)

                            shutil.copy2(original_path, os.path.join(new_version_dir, filename))
                            with open(os.path.join(new_version_dir, 'verify.txt'), 'w', encoding='utf-8') as vf:
                                vf.write(new_file_hash)
                            with open(os.path.join(new_version_dir, 'path.txt'), 'w', encoding='utf-8') as pf:
                                pf.write(original_path)
                            print(f"-> New unique version. Saved in ...\\{style_name}\\{next_index}")
        except PermissionError:
            print(f"Warning: Permission denied to some folders on drive {drive_letter}:\\ . Scanning will continue.")
            continue
    print(f"\n--- Organizer finished. Processed {processed_files_count} .ctb files. ---")


def main_merger(base_dir):
    """
    Merges CTB styles from the Resources folder into the final Styles folder and creates styles.json.
    """
    print("\n" + "="*40)
    print("### KROK 2: MERGOWANIE STYLÓW (TWORZENIE BIBLIOTEKI) ###")
    print("="*40)

    resources_dir = os.path.join(base_dir, "Resources")
    styles_dir = os.path.join(base_dir, "Styles")
    json_path = os.path.join(base_dir, "styles.json")

    if not os.path.isdir(resources_dir):
        print(f"Error: Source folder '{resources_dir}' does not exist. Run the organizer step first.")
        return

    print("Starting the style merging process...")
    if os.path.isdir(styles_dir):
        print(f"Removing old Styles directory: {styles_dir}")
        shutil.rmtree(styles_dir)
    os.makedirs(styles_dir)

    aggregated_data = {}
    print(f"Scanning folder '{resources_dir}'...")

    resource_count = 0
    for resource_name in os.listdir(resources_dir):
        resource_path = os.path.join(resources_dir, resource_name)
        if not os.path.isdir(resource_path): continue
        resource_count += 1

        for style_folder_name in os.listdir(resource_path):
            style_path = os.path.join(resource_path, style_folder_name)
            if not os.path.isdir(style_path): continue

            for version_name in os.listdir(style_path):
                version_path = os.path.join(style_path, version_name)
                if not os.path.isdir(version_path): continue

                try:
                    with open(os.path.join(version_path, 'verify.txt'), 'r', encoding='utf-8') as f:
                        verify_hash = f.read().strip()
                    with open(os.path.join(version_path, 'path.txt'), 'r', encoding='utf-8') as f:
                        original_paths = [line for line in f.read().splitlines() if line]

                    ctb_file = next((f for f in os.listdir(version_path) if f.lower().endswith('.ctb')), None)
                    if not ctb_file: continue

                    ctb_filename = os.path.basename(ctb_file)
                    source_ctb_path = os.path.join(version_path, ctb_file)

                    if ctb_filename not in aggregated_data: aggregated_data[ctb_filename] = {}
                    if verify_hash not in aggregated_data[ctb_filename]:
                        aggregated_data[ctb_filename][verify_hash] = {'source_path': source_ctb_path, 'locations': []}

                    aggregated_data[ctb_filename][verify_hash]['locations'].append({"resource": resource_name, "paths": original_paths})
                except FileNotFoundError:
                    continue

    print("Creating final library and styles.json file...")
    final_json_output = []
    total_versions_count = 0

    for ctb_filename, versions_data in aggregated_data.items():
        style_entry = {"name": ctb_filename, "versionsCount": len(versions_data), "versions": []}
        total_versions_count += len(versions_data)

        for verify_hash, data in versions_data.items():
            style_name_only = sanitize_filename(os.path.splitext(ctb_filename)[0])
            version_destination_folder = os.path.join(styles_dir, style_name_only, verify_hash)
            os.makedirs(version_destination_folder, exist_ok=True)
            destination_path = os.path.join(version_destination_folder, ctb_filename)
            shutil.copy2(data['source_path'], destination_path)
            relative_library_path = os.path.relpath(destination_path, styles_dir)
            version_entry = {
                "verify": verify_hash,
                "libraryPath": relative_library_path.replace("\\", "/"),
                "sources": []
            }
            for location in data['locations']:
                version_entry["sources"].append({"resource": location['resource'], "path": location['paths']})
            style_entry["versions"].append(version_entry)
        final_json_output.append(style_entry)

    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(final_json_output, f, ensure_ascii=False, indent=2)

    print("\n" + "="*30)
    print("Finished! Summary:")
    print(f"  > Resources processed: {resource_count}")
    print(f"  > Unique styles found: {len(aggregated_data)}")
    print(f"  > Total unique versions: {total_versions_count}")
    print(f"\nMerged library created in '{styles_dir}'")
    print(f"Metadata file saved as '{json_path}'")
    print("="*30)

def main():
    """
    Main function to run the entire process.
    """
    try:
        base_dir = get_base_path()

        # Ask user what they want to do
        choice = ''
        while choice not in ['1', '2', '3']:
            print("\nWhat would you like to do?")
            print("1. Scan drives for new .ctb files (Scan only)")
            print("2. Create the library from already found resources (Merge only)")
            print("3. Scan drives AND create the library (Full process)")
            choice = safe_input("Choose an option (1, 2, or 3): ").strip()

        if choice == '1':
            main_organizer(base_dir)
            print("\nScanning finished.")
        elif choice == '2':
            main_merger(base_dir)
            print("\nMerging finished.")
        elif choice == '3':
            main_organizer(base_dir)
            main_merger(base_dir)

        print("\nAll selected tasks completed successfully!")

    except Exception as e:
        print("\n" + "="*30)
        print(f"A CRITICAL ERROR OCCURRED: {e}")
        print("="*30)
    finally:
        # Wait for user to press Enter before closing the console.
        safe_input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()
