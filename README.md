<p align="center"> <img src="banner.jpg" alt="BranchTri – DNS Ág Kereső" width="600"> </p>

# 🧬 MyHeritage DNS Triangulációs és Ág-kereső Eszköz / DNA Triangulation & Branch Finder

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/) [![Pandas](https://img.shields.io/badge/pandas-2.0%2B-150458.svg)](https://pandas.pydata.org/) [![AI Powered](https://img.shields.io/badge/AI-Powered%20by%20Gemini-orange.svg)](https://deepmind.google/technologies/gemini/)

---

<details open> <summary><b>🇭🇺 Magyar nyelvű leírás (Kattints a kinyitáshoz/bezáráshoz)</b></summary>

<br>

Ez a projekt a **MyHeritage** által exportált DNS-szegmens adatok feldolgozását, egyesítését és elemzését automatizálja. A fejlesztés a **trianguláció (háromszögelés)** genetikális elvére épül: segítségével meghatározható, hogy egy ismeretlen rokon az **apai-nagyapai** vagy az **apai-nagyanyai** (vagy egyéb specifikus) felmenői ághoz tartozik-e.

> 🤖 **Megjegyzés:** A projekt kódbázisa és dokumentációja **Mesterséges Intelligencia (AI)** közreműködésével és támogatásával készült.

### 🛠️ Fő funkciók

* **`egyesito.py` (CSV Összefűző)**

  * A MyHeritage korlátozását áthidalva (amely egyszerre legfeljebb 7 rokon közös szegmenseit engedi letölteni) korlátlan számú letöltött `.csv` fájlt egyesít egyetlen master adatbázisba (`Shared_DNA.csv`).
  * Automatikus karakterkódolás-felismerés (UTF-8-SIG, UTF-8, ISO-8859-2, CP1250 stb.).
  * Fejlécek és duplikált adatsorok automatikus tisztítása.

* **`triangulator.V3.py` (Ág-kereső és Triangulátor)**

  * **Ékezet- és kis/nagybetű-független keresés:** A magyar és nemzetközi ékezetes neveket automatikusan normalizálja.
  * **Horgony-rokonok (Anchor Matches) kezelése:** Ismert felmenőjű rokonok hozzárendelése konkrét családfa-ágakhoz (pl. `apai-nagyanyai`).
  * **Kromoszóma-átfedés elemzés:** Szegmensről szegmensre vizsgálja a kezdő és záró pozíciók átfedését a megadott célszemélynél.
  * **Eredmény-összegzés:** Kiértékeli az átfedő szegmensek számát és meghatározza a legvalószínűbb származási ágat.

### 🚀 Használat

#### 1. Előfeltételek

Győződj meg róla, hogy a Python 3 és a `pandas` csomag telepítve van:

```bash
pip install pandas
```

#### 2. CSV fájlok egyesítése

1. Töltsd le a MyHeritage-ről a közös DNS-szegmenseket tartalmazó `.csv` fájlokat.
2. Másold az összes letöltött `.csv` fájlt a projekt mappájába.
3. Futtasd az egyesítő szkriptet:

```bash
python3 egyesito.py
```

#### 3. Ág-keresés futtatása

Indítsd el a triangulációs szkriptet:

```bash
python3 triangulator.V3.py
```

* **Fájl megadása:** Nyomj `Enter`-t az alapértelmezett `Shared_DNA.csv` használatához.
* **Ismert rokonok megadása:**
  1. Írd be egy ismert rokon nevét (pl. `Minta Péter`).
  2. Add meg a hozzá tartozó ágat (pl. `apai-nagyanyai`).
  3. Ismételd meg a többi horgony-rokonnal, majd nyomj `Enter`-t a befejezéshez.
* **Célszemély elemzése:** Írd be az elemzendő rokon nevét (pl. `Ismeretlen Anna`). A program kilistázza a kromoszómánkénti átfedéseket és kiírja a legvalószínűbb ágat.

</details>

---

<details> <summary><b>🇬🇧 English description (Click to expand/collapse)</b></summary>

<br>

A Python-based utility suite designed to consolidate and analyze MyHeritage shared DNA segment data. Using the genetic principle of chromosome triangulation, this tool helps determine whether an unknown DNA match belongs to your paternal-paternal, paternal-maternal, or other specific ancestral branches.

> 🤖 **Note:** This project’s codebase and documentation were developed with the assistance and collaboration of Artificial Intelligence (AI).

</details>

---

## ☕ Támogatás / Hívj meg egy kávéra

A **DNS ág kereső** nyílt forráskódú (MIT licenc) hobbi- és kutatóprojektként készül, hogy megkönnyítse a családi DNS-egyezések és szegmensek átlátható rendszerezését.

Ha hasznosnak találod az eszközt, segített rendet tenni a saját vagy a családod DNS-adatai között, és szívesen támogatnád a további fejlesztéseket, **hívj meg egy kávéra**:

* ☕ [Buy Me a Coffee](https://buymeacoffee.com/orczanz)
* 💳 [Revolut](https://revolut.me/orczanz)

Minden visszajelzésnek, hibajelzésnek és ötletnek is ugyanúgy örülök!
