// app.js - WERSJA 6.0 (Tylko `pywebview` i `js_api` bridge)

let API_BASE_URL = '';

// --- Elementy DOM ---
const stylesListDiv = document.getElementById('styles-list');
const viewerContainer = document.getElementById('viewer-container');
const comparisonContainer = document.getElementById('comparison-container');
const diffSummaryDiv = document.getElementById('diff-summary');
const welcomeMessageDiv = document.getElementById('welcome-message');
const searchBox = document.getElementById('search-box');

let allStylesData = [];
let activeStyleName = null;
let pinnedVersions = []; // Array of version objects { libraryPath, styleName, versionHash }
const MAX_PINNED = 5;
let showDetailedView = false;

// --- INICJALIZACJA ---

// Czekamy, aż API pywebview będzie gotowe
window.addEventListener('pywebviewready', () => {
    // Pobieramy URL z backendu
    window.pywebview.api.get_api_url().then(url => {
        API_BASE_URL = url;
        // Uruchamiamy główną logikę aplikacji
        initializeApp();
    });
});

async function initializeApp() {
    setupModalLogic(); // Inicjalizujemy logikę modala na starcie
    try {
        const response = await fetch(`${API_BASE_URL}/api/styles`);
        if (!response.ok) throw new Error(`Błąd serwera: ${response.statusText}`);
        allStylesData = await response.json();
        renderStylesList();
    } catch (error) {
        viewerContainer.innerHTML = `<div class="error">Nie udało się wczytać danych z serwera. Upewnij się, że skrypt <code>app.pyw</code> jest uruchomiony. <br><small>${error.message}</small></div>`;
    }
    searchBox.addEventListener('input', handleSearch);

    const detailsToggle = document.getElementById('details-toggle');
    detailsToggle.addEventListener('change', () => {
        showDetailedView = detailsToggle.checked;
        renderComparison();
    });

    // Implementacja przeciągania do przewijania
    let isDown = false;
    let startX;
    let scrollLeft;

    comparisonContainer.addEventListener('mousedown', (e) => {
        if (e.target.closest('a, button')) return;
        isDown = true;
        comparisonContainer.style.cursor = 'grabbing';
        startX = e.pageX - comparisonContainer.offsetLeft;
        scrollLeft = comparisonContainer.scrollLeft;
    });
    comparisonContainer.addEventListener('mouseleave', () => { isDown = false; comparisonContainer.style.cursor = 'grab'; });
    comparisonContainer.addEventListener('mouseup', () => { isDown = false; comparisonContainer.style.cursor = 'grab'; });
    comparisonContainer.addEventListener('mousemove', (e) => {
        if (!isDown) return;
        e.preventDefault();
        const x = e.pageX - comparisonContainer.offsetLeft;
        const walk = (x - startX) * 2;
        comparisonContainer.scrollLeft = scrollLeft - walk;
    });
}

// --- RENDEROWANIE I OBSŁUGA ZDARZEŃ ---

function renderStylesList() {
    const stylesHeader = document.getElementById('styles-list-header');
    const searchTerm = searchBox.value.toLowerCase().trim();
    stylesListDiv.innerHTML = '';

    const sortedStyles = allStylesData.sort((a, b) => a.name.localeCompare(b.name));

    let visibleCount = 0;
    sortedStyles.forEach(style => {
        if (style.name.toLowerCase().includes(searchTerm)) {
            const styleDiv = document.createElement('div');
            styleDiv.className = 'style-item';
            styleDiv.dataset.styleName = style.name;
            styleDiv.textContent = `${style.name} (${style.versionsCount} wersji)`;

            if (style.name === activeStyleName) {
                styleDiv.classList.add('active');
            }

            styleDiv.addEventListener('click', () => {
                activeStyleName = style.name;
                renderStylesList();
                renderComparison();
            });
            stylesListDiv.appendChild(styleDiv);
            visibleCount++;
        }
    });
    stylesHeader.textContent = `Znaleziono: ${visibleCount}`;
}

function handleSearch() {
    renderStylesList();
}

function toggleVersionPin(versionData) {
    const { libraryPath } = versionData;
    const existingIndex = pinnedVersions.findIndex(v => v.libraryPath === libraryPath);

    if (existingIndex > -1) {
        // Unpin
        pinnedVersions.splice(existingIndex, 1);
    } else {
        // Pin
        if (pinnedVersions.length < MAX_PINNED) {
            pinnedVersions.push(versionData);
        } else {
            alert(`Można przypiąć maksymalnie ${MAX_PINNED} wersji.`);
        }
    }
    renderComparison();
}

async function renderComparison() {
    if (!activeStyleName && pinnedVersions.length === 0) {
        welcomeMessageDiv.style.display = 'block';
        comparisonContainer.innerHTML = '';
        diffSummaryDiv.innerHTML = '';
        return;
    }

    welcomeMessageDiv.style.display = 'none';
    comparisonContainer.innerHTML = '<p>Wczytywanie wersji...</p>';
    diffSummaryDiv.innerHTML = '';

    let versionsToRender = [];
    const pinnedPaths = pinnedVersions.map(v => v.libraryPath);

    try {
        // 1. Fetch pinned versions
        for (const pinned of pinnedVersions) {
            const response = await fetch(`${API_BASE_URL}/api/style/${encodeURIComponent(pinned.libraryPath)}`);
            if (!response.ok) throw new Error(`Błąd serwera przy pobieraniu przypiętej wersji: ${response.statusText}`);
            const versionDetail = await response.json();
            versionDetail.styleName = pinned.styleName;
            versionDetail.versionHash = pinned.versionHash;
            versionDetail.libraryPath = pinned.libraryPath;
            // Find version number if possible
            const parentStyle = allStylesData.find(s => s.name === pinned.styleName);
            const versionIndex = parentStyle ? parentStyle.versions.findIndex(v => v.verify === pinned.versionHash) : -1;
            versionDetail.versionNumber = versionIndex !== -1 ? versionIndex + 1 : '?';
            versionsToRender.push(versionDetail);
        }

        // 2. Fetch active style versions (if any), excluding already pinned ones
        if (activeStyleName) {
            const styleData = allStylesData.find(s => s.name === activeStyleName);
            if (styleData) {
                const activeVersionsToFetch = styleData.versions.filter(v => !pinnedPaths.includes(v.libraryPath));
                for (const version of activeVersionsToFetch) {
                    const response = await fetch(`${API_BASE_URL}/api/style/${encodeURIComponent(version.libraryPath)}`);
                    if (!response.ok) throw new Error(`Błąd serwera przy pobieraniu aktywnej wersji: ${response.statusText}`);
                    const versionDetail = await response.json();
                     versionDetail.styleName = activeStyleName;
                     versionDetail.versionHash = version.verify;
                     versionDetail.libraryPath = version.libraryPath;
                     versionDetail.sources = version.sources;
                     versionDetail.versionNumber = styleData.versions.findIndex(v => v.verify === version.verify) + 1;
                     versionsToRender.push(versionDetail);
                }
            }
        }

        if (versionsToRender.length === 0) {
            comparisonContainer.innerHTML = '<p>Brak wersji do wyświetlenia.</p>';
            diffSummaryDiv.innerHTML = '';
            return;
        }

        const dynamicHeaders = showDetailedView ? getDynamicHeaders(versionsToRender) : [];
        comparisonContainer.innerHTML = '';
        versionsToRender.forEach(data => {
            const isPinned = pinnedPaths.includes(data.libraryPath);
            const styleElement = createStyleViewHtml(data, data.versionNumber, dynamicHeaders, isPinned);
            comparisonContainer.appendChild(styleElement);
        });

        // Defer summary generation
        if (versionsToRender.length > 1) {
             diffSummaryDiv.innerHTML = `<button id="generate-summary-btn" class="summary-toggle-btn">Generuj podsumowanie</button>`;
             document.getElementById('generate-summary-btn').addEventListener('click', () => {
                highlightAndSummarizeDifferences(versionsToRender);
             }, { once: true }); // Run only once
        } else {
            diffSummaryDiv.innerHTML = ``; // Clear summary if not enough versions
        }

    } catch (error) {
        comparisonContainer.innerHTML = `<div class="error">Błąd wczytywania wersji: ${error.message}</div>`;
    }
}

// --- TWORZENIE HTML I WIZUALIZACJI ---

const LINETYPE_MAP = { 0: 'Solid', 1: 'Dashed', 2: 'Dotted', 3: 'Dash Dot', 4: 'Short Dash', 5: 'Medium Dash', 6: 'Long Dash', 7: 'Short Dash x2', 8: 'Medium Dash x2', 9: 'Long Dash x2', 10: 'Medium Lang Dash', 11: 'Medium Dash Short Dash Short Dash', 12: 'Long Dash Short Dash', 13: 'Long Dash Dot Dot', 14: 'Long Dash Dot', 15: 'Medium Dash Dot Short Dash Dot', 16: 'Sparse Dot', 17: 'ISO Dash', 18: 'ISO Dash Space', 19: 'ISO Long Dash Dot', 20: 'ISO Long Dash Double Dot', 21: 'ISO Long Dash Triple Dot', 22: 'ISO Dot', 23: 'ISO Long Dash Short Dash', 24: 'ISO Long Dash Double Short Dash', 25: 'ISO Dash Dot', 26: 'ISO Double Dash Dot', 27: 'ISO Dash Double Dot', 28: 'ISO Double Dash Double Dot', 29: 'ISO Dash Triple Dot', 30: 'ISO Double Dash Triple Dot', 31: 'wg obiektu' };
const END_STYLE_MAP = { 0: 'Butt', 1: 'Square', 2: 'Round', 3: 'Diamond', 4: 'wg obiektu' };
const JOIN_STYLE_MAP = { 0: 'Miter', 1: 'Bevel', 2: 'Round', 3: 'Diamond', 5: 'wg obiektu' };
const FILL_STYLE_MAP = { 64: 'Solid', 65: 'Checkerboard', 66: 'Crosshatch', 67: 'Diamonds', 68: 'Horizontal Bars', 69: 'Slant Left', 70: 'Slant Right', 71: 'Square Dots', 72: 'Vertical Bars', 73: 'wg obiektu' };

const PROPERTY_DEFAULTS = {
    screen: '100',
    physical_pen_number: '0',
    virtual_pen_number: '0',
    linetype: '31',
    adaptive_linetype: 'TRUE',
    end_style: '4',
    join_style: '5',
    fill_style: '73'
};

const HEADER_LABELS = {
    screen: 'Screening',
    physical_pen_number: 'Pisak fiz.',
    virtual_pen_number: 'Pisak wirt.',
    linetype: 'Rodzaj linii',
    adaptive_linetype: 'Adaptacja',
    end_style: 'Zakończenie',
    join_style: 'Połączenie',
    fill_style: 'Wypełnienie'
};

function getDynamicHeaders(versions) {
    const headers = new Set();
    versions.forEach(version => {
        Object.values(version.plot_style).forEach(style => {
            for (const prop in PROPERTY_DEFAULTS) {
                if (style.hasOwnProperty(prop) && style[prop] !== PROPERTY_DEFAULTS[prop]) {
                    headers.add(prop);
                }
            }
        });
    });
    return Array.from(headers);
}

function createStyleViewHtml(data, versionNumber, dynamicHeaders, isPinned = false) {
    const styleViewDiv = document.createElement('div');
    styleViewDiv.className = 'style-view';
    styleViewDiv.dataset.hash = data.versionHash;
    if (isPinned) {
        styleViewDiv.classList.add('pinned-version');
    }

    const tableContainer = document.createElement('div');
    tableContainer.className = 'table-container';

    const headerDiv = document.createElement('div');
    headerDiv.className = 'style-view-header';
    const h4 = document.createElement('h4');
    const versionSpan = document.createElement('span');
    versionSpan.textContent = `${data.styleName} - Wersja ${versionNumber}`;

    // New pin button for each version card
    const pinBtn = document.createElement('button');
    pinBtn.className = 'pin-btn'; // A new class for styling
    pinBtn.innerHTML = isPinned ? '&#x274C;' : '&#x1F4CC;'; // Red X or Pushpin
    pinBtn.title = isPinned ? 'Odepnij wersję' : 'Przypnij wersję';
    pinBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        const versionData = {
            libraryPath: data.libraryPath,
            styleName: data.styleName,
            versionHash: data.versionHash
        };
        toggleVersionPin(versionData);
    });

    h4.append(versionSpan, pinBtn);
    const small = document.createElement('small');
    small.title = data.versionHash;
    small.textContent = `${data.versionHash.substring(0, 12)}...`;
    const buttonGroup = document.createElement('div');
    buttonGroup.className = 'button-group';
    const showRawBtn = document.createElement('button');
    showRawBtn.className = 'show-raw-btn';
    showRawBtn.dataset.path = encodeURIComponent(data.libraryPath);
    showRawBtn.textContent = 'Pokaż';
    const downloadLink = document.createElement('a');
    downloadLink.href = `${API_BASE_URL}/api/download/${encodeURIComponent(data.libraryPath)}`;
    downloadLink.className = 'download-btn';
    downloadLink.textContent = 'Pobierz';
    downloadLink.download = true;
    buttonGroup.append(showRawBtn, downloadLink);
    headerDiv.append(h4, small, buttonGroup);

    const table = document.createElement('table');
    const thead = document.createElement('thead');
    thead.innerHTML = `<tr><th>ACI</th><th>Kolor</th><th>Podgląd</th><th>Grubość</th>${dynamicHeaders.map(h => `<th>${HEADER_LABELS[h] || h}</th>`).join('')}</tr>`;
    const tbody = document.createElement('tbody');
    const sortedLineweights = Object.entries(data.custom_lineweight_table || {}).sort(([keyA], [keyB]) => parseInt(keyA, 10) - parseInt(keyB, 10)).map(entry => entry[1]);
    Object.entries(data.plot_style)
        .sort(([idxA], [idxB]) => parseInt(idxA, 10) - parseInt(idxB, 10))
        .forEach(([index, style]) => {
            const row = tbody.insertRow();
            row.dataset.colorIndex = parseInt(index, 10) + 1;
            const colorIndex = parseInt(index, 10);
            const plotColorRGB = convertBGRToIntToRGB(parseInt(style.color, 10));
            const aciColor = ACI_COLORS[colorIndex + 1] || 'transparent';
            const lineweightId = parseInt(style.lineweight, 10);
            let lineweightMm = 0;
            let lineweightText = 'wg obiektu';
            if (lineweightId > 0 && (lineweightId - 1) < sortedLineweights.length) {
                const rawLineweight = parseFloat(sortedLineweights[lineweightId - 1]);
                lineweightMm = Math.round(rawLineweight * 100) / 100;
                lineweightText = `${lineweightMm.toFixed(2)} mm`;
            }
            const useObjectColor = style.color_policy === '1';
            const colorSwatchClass = useObjectColor ? 'color-swatch use-object-color' : 'color-swatch';
            const plotColorDisplay = `<span class="${colorSwatchClass}" style="background-color: ${plotColorRGB};" title="Kolor wydruku: ${style.name}"></span>`;
            const finalHeight = Math.round(Math.max(1, lineweightMm * 10));

            let dynamicCells = '';
            dynamicHeaders.forEach(headerKey => {
                let value = style[headerKey];
                let displayValue = '-';
                if (value !== undefined && value !== PROPERTY_DEFAULTS[headerKey]) {
                    displayValue = value;
                    if (headerKey === 'linetype') displayValue = LINETYPE_MAP[value] || value;
                    else if (headerKey === 'end_style') displayValue = END_STYLE_MAP[value] || value;
                    else if (headerKey === 'join_style') displayValue = JOIN_STYLE_MAP[value] || value;
                    else if (headerKey === 'fill_style') displayValue = FILL_STYLE_MAP[value] || value;
                    else if (headerKey === 'adaptive_linetype' && value === 'FALSE') displayValue = 'Wyłączona';
                    else if (headerKey === 'screen') displayValue = `${value}%`;
                }
                dynamicCells += `<td>${displayValue}</td>`;
            });
            row.innerHTML = `<td><span class="color-swatch" style="background-color: ${aciColor};"></span> ${colorIndex + 1}</td><td>${plotColorDisplay}</td><td><div class="lineweight-preview"><div style="height: ${finalHeight}px;"></div></div></td><td>${lineweightText}</td>${dynamicCells}`;
        });
    table.append(thead, tbody);
    tableContainer.append(headerDiv, table);

    const sourceLocationsDiv = document.createElement('div');
    sourceLocationsDiv.className = 'source-locations';
    sourceLocationsDiv.innerHTML = (data.sources || []).map(source => `<h5>Zasób: ${source.resource}</h5><ul>${(source.path || []).map(p => `<li>${p}</li>`).join('')}</ul>`).join('');
    styleViewDiv.append(tableContainer, sourceLocationsDiv);
    return styleViewDiv;
}

function highlightAndSummarizeDifferences(versions) {
    diffSummaryDiv.innerHTML = ''; // Clear previous summary

    const mainTitle = document.createElement('h3');
    mainTitle.textContent = 'Podsumowanie różnic';
    diffSummaryDiv.appendChild(mainTitle);

    const dynamicHeaders = getDynamicHeaders(versions);
    let hasDifferences = false;

    const getDiffs = (baseVersion, compareVersion) => {
        let diffs = [];
        const baseLineweights = Object.entries(baseVersion.custom_lineweight_table || {}).sort(([keyA], [keyB]) => parseInt(keyA) - parseInt(keyB)).map(entry => entry[1]);
        const compareLineweights = Object.entries(compareVersion.custom_lineweight_table || {}).sort(([keyA], [keyB]) => parseInt(keyA) - parseInt(keyB)).map(entry => entry[1]);
        Object.keys(baseVersion.plot_style).forEach(styleIndex => {
            const baseStyle = baseVersion.plot_style[styleIndex];
            const compareStyle = compareVersion.plot_style[styleIndex];
            if (!compareStyle) return;
            let diffDetails = [];
            const propsToCompare = new Set(['lineweight', ...dynamicHeaders, 'color', 'color_policy']);
            propsToCompare.forEach(prop => {
                const baseValue = baseStyle[prop] || PROPERTY_DEFAULTS[prop] || '';
                const compareValue = compareStyle[prop] || PROPERTY_DEFAULTS[prop] || '';
                if (baseValue !== compareValue) {
                    let baseDisplay = baseValue, compareDisplay = compareValue;
                    let label = HEADER_LABELS[prop] || prop;
                    if (prop === 'lineweight') {
                        baseDisplay = baseValue > 0 ? `${parseFloat(baseLineweights[baseValue-1] || 0).toFixed(2)}mm` : 'wg obiektu';
                        compareDisplay = compareValue > 0 ? `${parseFloat(compareLineweights[compareValue-1] || 0).toFixed(2)}mm` : 'wg obiektu';
                        diffDetails.push(`grubość: <b>${baseDisplay}</b> → <b>${compareDisplay}</b>`);
                    } else if (prop !== 'color' && prop !== 'color_policy') {
                        if (prop.includes('style')) {
                            const map = prop.includes('end') ? END_STYLE_MAP : (prop.includes('join') ? JOIN_STYLE_MAP : FILL_STYLE_MAP);
                            baseDisplay = map[baseValue] || baseValue;
                            compareDisplay = map[compareValue] || compareValue;
                        } else if (prop === 'adaptive_linetype') {
                            baseDisplay = baseValue === 'FALSE' ? 'Wyłączona' : 'Włączona';
                            compareDisplay = compareValue === 'FALSE' ? 'Wyłączona' : 'Włączona';
                        }
                        diffDetails.push(`${label}: <b>${baseDisplay}</b> → <b>${compareDisplay}</b>`);
                    }
                }
            });
            const colorChanged = baseStyle.color !== compareStyle.color;
            const policyChanged = (baseStyle.color_policy || '0') !== (compareStyle.color_policy || '0');
            if (colorChanged || policyChanged) {
                const baseColor = convertBGRToIntToRGB(parseInt(baseStyle.color, 10));
                const compareColor = convertBGRToIntToRGB(parseInt(compareStyle.color, 10));
                const baseIsObject = (baseStyle.color_policy === '1');
                const compareIsObject = (compareStyle.color_policy === '1');
                const baseClass = baseIsObject ? ' use-object-color' : '';
                const compareClass = compareIsObject ? ' use-object-color' : '';
                diffDetails.unshift(`kolor: <span class="color-swatch-small${baseClass}" style="background-color:${baseColor};"></span> → <span class="color-swatch-small${compareClass}" style="background-color:${compareColor};"></span>`);
            }
            if (diffDetails.length > 0) {
                const colorId = parseInt(styleIndex, 10) + 1;
                diffs.push({ colorId, details: diffDetails });
                const baseRow = document.querySelector(`[data-hash="${baseVersion.versionHash}"] tr[data-color-index="${colorId}"]`);
                const compareRow = document.querySelector(`[data-hash="${compareVersion.versionHash}"] tr[data-color-index="${colorId}"]`);
                if (baseRow) baseRow.classList.add('diff-highlight');
                if (compareRow) compareRow.classList.add('diff-highlight');
            }
        });
        return diffs;
    };

    const createCollapsibleSection = (title, diffs) => {
        hasDifferences = true;
        const header = document.createElement('div');
        header.className = 'diff-summary-header';

        const titleH4 = document.createElement('h4');
        titleH4.textContent = title;
        header.appendChild(titleH4);

        const toggleBtn = document.createElement('button');
        toggleBtn.className = 'summary-toggle-btn';
        toggleBtn.innerHTML = 'Rozwiń &#9662;';
        header.appendChild(toggleBtn);

        const content = document.createElement('ul');
        content.className = 'diff-summary-content collapsed';
        content.innerHTML = diffs.map(d => `<li><b>Kolor ${d.colorId}</b>: ${d.details.join(', ')}</li>`).join('');

        header.addEventListener('click', () => {
            const isCollapsed = content.classList.toggle('collapsed');
            toggleBtn.innerHTML = isCollapsed ? 'Rozwiń &#9662;' : 'Zwiń &#9652;';
        });

        diffSummaryDiv.append(header, content);
    };

    const groupedStyles = versions.reduce((acc, version) => {
        if (!acc[version.styleName]) acc[version.styleName] = [];
        acc[version.styleName].push(version);
        return acc;
    }, {});

    for (const styleName in groupedStyles) {
        const styleVersions = groupedStyles[styleName];
        if (styleVersions.length > 1) {
            const baseVersion = styleVersions[0];
            for (let i = 1; i < styleVersions.length; i++) {
                const compareVersion = styleVersions[i];
                const diffs = getDiffs(baseVersion, compareVersion);
                if (diffs.length > 0) {
                    createCollapsibleSection(`Różnice wewnątrz stylu "${styleName}" (Wersja 1 vs Wersja ${compareVersion.versionNumber})`, diffs);
                }
            }
        }
    }

    const styleNames = Object.keys(groupedStyles);
    if (styleNames.length > 1) {
        const style1_base = groupedStyles[styleNames[0]][0];
        const style2_base = groupedStyles[styleNames[1]][0];
        const diffs = getDiffs(style1_base, style2_base);
        if (diffs.length > 0) {
            createCollapsibleSection(`Różnice między stylami "${styleNames[0]}" (Wersja 1) vs "${styleNames[1]}" (Wersja 1)`, diffs);
        }
    }

    if (!hasDifferences) {
        diffSummaryDiv.innerHTML += `<p>✅ Porównywane wersje są identyczne.</p>`;
    }
}

// --- FUNKCJE POMOCNICZE ---

function convertBGRToIntToRGB(bgrInt) {
    if (bgrInt === -1023410176) return "black";
    if (bgrInt < 0) bgrInt = 0xFFFFFFFF + bgrInt + 1;
    const blue = bgrInt & 0xff;
    const green = (bgrInt >> 8) & 0xff;
    const red = (bgrInt >> 16) & 0xff;
    return `rgb(${red}, ${green}, ${blue})`;
}

// --- LOGIKA MODALA ---
function setupModalLogic() {
    const modal = document.getElementById('raw-content-modal');
    if (!modal) return; // Zabezpieczenie

    const closeBtn = modal.querySelector('.close-button');
    const copyBtn = document.getElementById('copy-content-btn');
    const convertBtn = document.getElementById('convert-to-json-btn');
    const showRawBtn = document.getElementById('modal-show-raw-btn');
    const contentPre = document.getElementById('raw-content-pre');
    const modalTitle = modal.querySelector('h2');

    let currentRawText = '';
    let currentJsonText = '';

    const resetModalState = () => {
        modalTitle.textContent = 'Surowa zawartość pliku CTB';
        convertBtn.style.display = 'inline-block';
        showRawBtn.style.display = 'none';
        currentJsonText = '';
    };

    const closeModal = () => {
        modal.style.display = 'none';
        resetModalState();
    };

    closeBtn.addEventListener('click', closeModal);
    window.addEventListener('click', (event) => {
        if (event.target === modal) {
            closeModal();
        }
    });

    copyBtn.addEventListener('click', () => {
        navigator.clipboard.writeText(contentPre.textContent).then(() => {
            copyBtn.textContent = 'Skopiowano!';
            setTimeout(() => { copyBtn.textContent = 'Kopiuj do schowka'; }, 2000);
        }).catch(err => {
            console.error('Błąd kopiowania:', err);
            copyBtn.textContent = 'Błąd!';
            setTimeout(() => { copyBtn.textContent = 'Kopiuj do schowka'; }, 2000);
        });
    });

    convertBtn.addEventListener('click', async () => {
        if (currentJsonText) {
            contentPre.textContent = currentJsonText;
        } else {
            const libraryPath = modal.dataset.libraryPath;
            if (!libraryPath) return;

            contentPre.textContent = 'Konwertowanie...';
            try {
                const response = await fetch(`${API_BASE_URL}/api/style/${libraryPath}`);
                if (!response.ok) throw new Error(`Błąd serwera: ${response.status}`);
                const jsonData = await response.json();
                currentJsonText = JSON.stringify(jsonData, null, 2);
                contentPre.textContent = currentJsonText;
            } catch (error) {
                contentPre.textContent = `Nie udało się przekonwertować na JSON:\n${error.message}`;
            }
        }
        modalTitle.textContent = 'Zawartość pliku jako JSON';
        convertBtn.style.display = 'none';
        showRawBtn.style.display = 'inline-block';
    });

    showRawBtn.addEventListener('click', () => {
        contentPre.textContent = currentRawText;
        modalTitle.textContent = 'Surowa zawartość pliku CTB';
        convertBtn.style.display = 'inline-block';
        showRawBtn.style.display = 'none';
    });

    viewerContainer.addEventListener('click', async (event) => {
        if (event.target.classList.contains('show-raw-btn')) {
            resetModalState();
            const libraryPath = event.target.dataset.path;
            modal.dataset.libraryPath = libraryPath;

            contentPre.textContent = 'Wczytywanie...';
            modal.style.display = 'block';

            try {
                const response = await fetch(`${API_BASE_URL}/api/raw-style/${libraryPath}`);
                if (!response.ok) throw new Error(`Błąd serwera: ${response.status}`);
                currentRawText = await response.text();
                contentPre.textContent = currentRawText;
            } catch (error) {
                contentPre.textContent = `Nie udało się wczytać danych:\n${error.message}`;
            }
        }
    });
}