

# CTB Style Browser & Merger - User Guide

This guide will help you use the CTB Style Browser and the accompanying Merger utility.

---

## CTB Style Browser (`CTB_Style_Browser.exe`)

This is the main application for viewing and comparing AutoCAD `.ctb` plot style files.

### How to Use

1.  **Launch the application:** Double-click on `CTB_Style_Browser.exe`.
2.  **Browse Styles:** On the left-hand side, you will see a list of all unique `.ctb` style files found by the merger. The number in parentheses indicates how many different versions of that style were found.
3.  **View a Style:** Click on a style name in the list. All found versions of that style will be displayed in the main window, showing a detailed table of their properties (colors, lineweights, etc.).
4.  **Pin for Comparison:** To compare specific versions (even from different styles), click the pushpin icon (`📌`) at the top of a version's card. You can pin up to 5 versions. Pinned versions will remain on screen as you browse other styles. To unpin, click the red 'X' icon (`❌`).
5.  **Generate Summary:** When more than one version is displayed, a "Generate summary" button will appear. Click it to see a highlighted list of differences between the versions.
6.  **Download a Version:** Each version card has a "Pobierz" (Download) button to save a copy of that specific `.ctb` file.

---

## CTB Merger (`merger_ctb.exe`)

This is a command-line utility used to find `.ctb` files on your computer and build the library that the Style Browser uses.

**You must run this tool from a command prompt (like `cmd.exe` or PowerShell).**

### How to Use

1.  **Open a command prompt:**
    *   Navigate to the `scripts` folder inside your release directory.
    *   You can do this by typing `cd path\to\release\folder\scripts` in the command prompt.
2.  **Run the executable:** Type `merger_ctb.exe` and press Enter.
3.  **Choose an option:** The tool will present you with three choices:
    *   **1. Scan drives for new .ctb files (Scan only):** This will search your computer's drives for `.ctb` files. You will be asked which drives to scan (e.g., `C` or `C,D`) and for a "resource name" (a name for this collection of files, like "My PC"). This step finds and organizes the files but does not create the final library for the browser.
    *   **2. Create the library from already found resources (Merge only):** This takes all the files found during previous scans and creates/updates the `styles.json` file and `Styles` folder that the main browser application uses. Use this if you have already scanned and just want to rebuild the library.
    *   **3. Scan drives AND create the library (Full process):** This performs both steps 1 and 2 in sequence. This is the best option for your first time running the tool.

After running the merger, you can launch `CTB_Style_Browser.exe` to see the results.

# **Przeglądarka i Kreator Stylów CTB \- Instrukcja Obsługi**

Ten przewodnik pomoże Ci w korzystaniu z Przeglądarki Stylów CTB oraz towarzyszącego jej narzędzia Kreatora.

## **Przeglądarka Stylów CTB (CTB\_Style\_Browser.exe)**

Jest to główna aplikacja do przeglądania i porównywania plików stylów wydruku .ctb programu AutoCAD.

### **Jak używać**

1. **Uruchom aplikację:** Kliknij dwukrotnie na CTB\_Style\_Browser.exe.  
2. **Przeglądaj style:** Po lewej stronie zobaczysz listę wszystkich unikalnych plików stylów .ctb znalezionych przez kreatora. Liczba w nawiasie wskazuje, ile różnych wersji danego stylu zostało znalezionych.  
3. **Wyświetl styl:** Kliknij na nazwę stylu na liście. Wszystkie znalezione wersje tego stylu zostaną wyświetlone w głównym oknie, pokazując szczegółową tabelę ich właściwości (kolory, grubości linii itp.).  
4. **Przypnij do porównania:** Aby porównać określone wersje (nawet z różnych stylów), kliknij ikonę pinezki (📌) na górze karty wersji. Możesz przypiąć do 5 wersji. Przypięte wersje pozostaną na ekranie podczas przeglądania innych stylów. Aby odpiąć, kliknij czerwoną ikonę 'X' (❌).  
5. **Pobierz wersję:** Każda karta wersji ma przycisk "Pobierz" (Download), aby zapisać kopię tego konkretnego pliku .ctb.

## **Zgrywanie plików CTB (merger\_ctb.exe)**

Jest to narzędzie wiersza poleceń służące do wyszukiwania plików .ctb na Twoim komputerze i budowania biblioteki, z której korzysta Przeglądarka Stylów.

### **Jak używać**

1. **Uruchom plik wykonywalny:** Znajdź merger\_ctb.exe i kliknij go.  
2. **Wybierz opcję:** Narzędzie przedstawi Ci trzy możliwości:  
   * **1\. Skanuj dyski w poszukiwaniu nowych plików .ctb (Tylko skanowanie):** Ta opcja przeszuka dyski Twojego komputera w poszukiwaniu plików .ctb. Zostaniesz poproszony o wskazanie, które dyski przeskanować (np. C lub C,D) oraz o "nazwę zasobu" (nazwę dla tej kolekcji plików, np. "Mój PC"). Ten krok znajduje i organizuje pliki, ale nie tworzy ostatecznej biblioteki dla przeglądarki.  
   * **2\. Stwórz bibliotekę z już znalezionych zasobów (Tylko tworzenie):** Ta opcja pobiera wszystkie pliki znalezione podczas poprzednich skanowań i tworzy/aktualizuje plik styles.json oraz folder Styles, z których korzysta główna aplikacja przeglądarki. Użyj tej opcji, jeśli już przeprowadziłeś skanowanie i chcesz tylko odbudować bibliotekę.  
   * **3\. Skanuj dyski I stwórz bibliotekę (Pełny proces):** Ta opcja wykonuje kroki 1 i 2 po kolei. Jest to najlepsza opcja przy pierwszym uruchomieniu narzędzia.

Po uruchomieniu kreatora możesz uruchomić CTB\_Style\_Browser.exe, aby zobaczyć wyniki.
