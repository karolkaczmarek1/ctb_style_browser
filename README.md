# Przeglądarka Stylów CTB

Prosta aplikacja desktopowa do przeglądania, analizowania i pobierania plików stylów `.ctb` używanych w programach CAD. Aplikacja została zbudowana przy użyciu Python, Flask i pywebview.

## Opis działania

Aplikacja uruchamia lokalny serwer Flask, który służy jako backend API do odczytywania plików `.ctb`. Interfejs użytkownika jest zbudowany w HTML, CSS i JavaScript i jest wyświetlany w oknie aplikacji przy użyciu `pywebview`.

Główne funkcje:
- Listowanie dostępnych stylów na podstawie pliku `styles.json`.
- Wyświetlanie szczegółowych, sparsowanych danych z wybranego pliku `.ctb`.
- Podgląd surowej, zdekompresowanej zawartości tekstowej pliku `.ctb`.
- Możliwość pobrania oryginalnego pliku `.ctb`.

Aplikacja została zaprojektowana tak, aby działać jako samodzielny plik wykonywalny (`.exe`), który do poprawnego działania wymaga obecności katalogu `Styles` oraz pliku `styles.json` w tym samym folderze.

## Instalacja i uruchomienie (dla deweloperów)

1.  **Sklonuj repozytorium:**
    ```bash
    git clone <adres-repozytorium>
    cd <nazwa-katalogu>
    ```

2.  **Utwórz i aktywuj wirtualne środowisko:**
    ```bash
    python -m venv venv
    # Windows
    venv\Scripts\activate
    # macOS/Linux
    source venv/bin/activate
    ```

3.  **Zainstaluj wymagane biblioteki:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Przygotuj zasoby i bibliotekę `styles.json`:**
    Do działania aplikacji niezbędne są folder `Styles` i plik `styles.json`. Są one generowane przez skrypt `scripts/merger_ctb.py`.
    - Uruchom skrypt, aby przeskanować dyski w poszukiwaniu plików `.ctb`, a następnie utworzyć z nich bibliotekę:
      ```bash
      python scripts/merger_ctb.py
      ```
    - Postępuj zgodnie z instrukcjami na ekranie.

5.  **Uruchom aplikację:**
    ```bash
    python app/app.pyw
    ```

## Budowanie plików wykonywalnych (.exe)

Proces budowania został zautomatyzowany za pomocą skryptu `build_release.bat`. Skrypt ten tworzy środowisko wirtualne, instaluje zależności, buduje aplikację oraz skrypt `merger_ctb.py`, a na końcu tworzy gotowy do dystrybucji folder `release`.

**Aby zbudować wszystko, uruchom:**
```bash
build_release.bat
```

### Ręczne budowanie

Jeśli chcesz ręcznie zbudować poszczególne komponenty:

1.  **Zainstaluj zależności (w tym PyInstaller):**
    ```bash
    pip install -r requirements.txt
    ```

2.  **Zbuduj główną aplikację:**
    ```bash
    pyinstaller build.spec
    ```
    *Gotowy plik znajdziesz w `dist/CTB_Style_Browser.exe`.*

3.  **Zbuduj skrypt narzędziowy `merger_ctb.py`:**
    ```bash
    pyinstaller --onefile --clean --noconsole scripts/merger_ctb.py
    ```
    *Gotowy plik znajdziesz w `dist/merger_ctb.exe`.*

## Struktura folderu `release`

Po uruchomieniu skryptu `build_release.bat`, w folderze `release` znajdą się wszystkie pliki potrzebne do działania aplikacji:
```
/release/
|-- CTB_Style_Browser.exe  (główna aplikacja)
|-- merger_ctb.exe         (narzędzie do tworzenia biblioteki)
|-- Styles/                (folder z biblioteką stylów)
|-- Resources/             (folder z surowymi, znalezionymi stylami)
|-- styles.json            (plik z metadanymi dla aplikacji)
|-- README.md              (ta dokumentacja)
```
**Ważne:** Aplikacja `CTB_Style_Browser.exe` do działania wymaga obecności folderów `Styles`, `Resources` oraz pliku `styles.json` w tym samym katalogu.
