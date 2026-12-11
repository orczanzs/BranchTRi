import json
from pathlib import Path
import unicodedata
import pandas as pd

MAIN_BRANCHES = [
    "Apai-nagypapa",
    "Apai-nagymama",
    "Anyai-nagypapa",
    "Anyai-nagymama",
]

RELATIONSHIP_TYPES = {
    "1": ("Apai-nagypapa ága", ["Apai-nagypapa"], 1.0),
    "2": ("Apai-nagymama ága", ["Apai-nagymama"], 1.0),
    "3": ("Anyai-nagypapa ága", ["Anyai-nagypapa"], 1.0),
    "4": ("Anyai-nagymama ága", ["Anyai-nagymama"], 1.0),
    "5": (
        "Apai oldali rokon (Apai-nagypapa + Apai-nagymama)",
        ["Apai-nagypapa", "Apai-nagymama"],
        0.75,
    ),
    "6": (
        "Anyai oldali rokon (Anyai-nagypapa + Anyai-nagymama)",
        ["Anyai-nagypapa", "Anyai-nagymama"],
        0.75,
    ),
    "7": (
        "Mindkét oldal / Saját gyermek vagy unoka (Mind a 4 nagyszülői ág)",
        MAIN_BRANCHES,
        0.50,
    ),
}

DEFAULT_ANCHORS_FILE = "anchors_v2.json"


def normalize_text(text):
    """Eltávolítja az ékezeteket, felesleges szóközöket és kisbetűsíti a szöveget."""
    if not isinstance(text, str) or pd.isna(text):
        return ""
    text = (
        unicodedata.normalize("NFD", text)
        .encode("ascii", "ignore")
        .decode("utf-8")
    )
    return " ".join(text.lower().strip().split())


def load_data(filepath):
    """Beolvassa és előkészíti a CSV fájlt több kódolás kipróbálásával."""
    encodings = ["utf-8-sig", "utf-8", "cp1250", "iso-8859-2", "latin1"]
    last_error = None

    for encoding in encodings:
        try:
            df = pd.read_csv(
                filepath, sep=None, engine="python", encoding=encoding
            )
            df.columns = df.columns.str.strip().str.replace('"', "")

            for col in [
                "Chromosome",
                "Start Location",
                "End Location",
                "Centimorgans",
            ]:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors="coerce")

            df = df.dropna(
                subset=["Chromosome", "Start Location", "End Location"]
            ).copy()

            if "Match Name" not in df.columns:
                raise KeyError("A 'Match Name' oszlop nem található a CSV-ben!")

            df["Match_Name_Clean"] = df["Match Name"].apply(normalize_text)
            df["Start Location"] = df["Start Location"].astype("int64")
            df["End Location"] = df["End Location"].astype("int64")
            return df

        except (UnicodeDecodeError, pd.errors.EmptyDataError) as e:
            last_error = e
            continue
        except Exception:
            raise

    raise RuntimeError(
        f"A CSV fájl nem olvasható vagy hibás ({last_error})."
    )


def choose_relationship():
    """Bekéri a rokoni kategóriát, és visszaadja (ágak_listája, súly)."""
    print("\nVÁLASSZ ROKONI KAPCSOLATOT / ÁGOT:\n")
    for key, (label, _, weight) in RELATIONSHIP_TYPES.items():
        print(f"{key:2}. {label}  [súly: {weight:.2f}]")

    while True:
        choice = input("\nVálasztott szám: ").strip()
        if choice in RELATIONSHIP_TYPES:
            _, branches, weight = RELATIONSHIP_TYPES[choice]
            return list(branches), weight
        print("Hibás választás. A listában szereplő számot add meg!")


def resolve_anchor_path(user_path=None):
    """Feloldja a horgony JSON elérési útját (aktuális mappa, majd a szkript mappája)."""
    if isinstance(user_path, Path):
        p = user_path.expanduser()
    else:
        raw = (
            str(user_path).strip()
            if user_path is not None
            else DEFAULT_ANCHORS_FILE
        )
        p = Path(raw or DEFAULT_ANCHORS_FILE).expanduser()

    if p.exists():
        return p

    if not p.is_absolute():
        script_dir_candidate = Path(__file__).resolve().parent / p
        if script_dir_candidate.exists():
            return script_dir_candidate

    return p


def save_anchors(relatives, path=DEFAULT_ANCHORS_FILE):
    target = Path(path).expanduser()
    if target.parent and not target.parent.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
    with open(target, "w", encoding="utf-8") as f:
        json.dump(relatives, f, ensure_ascii=False, indent=2)
    print(f"-> Horgonyok elmentve ide: {target}")


def load_anchors(path=DEFAULT_ANCHORS_FILE):
    p = resolve_anchor_path(path)
    if not p.exists():
        return {}, p
    with open(p, "r", encoding="utf-8") as f:
        data = json.load(f)
    return (data if isinstance(data, dict) else {}), p


def add_known_relatives():
    """Horgonyrokonok megadása vagy betöltése tetszőleges JSON fájlból."""
    relatives = {}
    print("\n" + "=" * 55)
    print("ISMERT ROKONOK (HORGONYOK) KEZELÉSE")
    print("=" * 55)

    anchor_path_input = input(
        f"Horgony JSON fájl elérési útja [ENTER = {DEFAULT_ANCHORS_FILE}]: "
    ).strip()
    active_path = resolve_anchor_path(anchor_path_input or DEFAULT_ANCHORS_FILE)

    saved, resolved_p = load_anchors(active_path)
    if saved:
        use_saved = (
            input(
                f"Találtam mentett horgonyokat ({len(saved)} db) itt: {resolved_p}\n"
                f"Betöltöd őket? (i/n): "
            )
            .strip()
            .lower()
        )
        if use_saved in ("i", "y", "igen", "yes"):
            relatives.update(saved)
    elif anchor_path_input:
        print(
            f"-> A megadott fájl még nem létezik ({resolved_p}); újonnan hozható létre."
        )

    while True:
        name_input = input(
            "\nÚj rokon neve (ahogy a CSV-ben szerepel, ENTER = továbblépés): "
        ).strip()
        if not name_input:
            break

        clean_name = normalize_text(name_input)
        target_branches, weight = choose_relationship()
        relatives[clean_name] = {
            "display_name": name_input,
            "branches": target_branches,
            "weight": weight,
        }

    if relatives:
        save_choice = (
            input(f"Elmented a horgonyokat ide: {active_path}? (i/n): ")
            .strip()
            .lower()
        )
        if save_choice in ("i", "y", "igen", "yes"):
            custom_out = input(
                f"Mentési útvonal [ENTER = {active_path}]: "
            ).strip()
            save_anchors(relatives, custom_out or active_path)

    return relatives


def analyse_match(
    df,
    target_name,
    known_relatives,
    min_overlap_bp=1,
    triangulation_bonus=0.20,
):
    """Elemzi az átfedő szegmenseket, háromszögelési bónusszal és részletes bontással."""
    target_clean = normalize_text(target_name)
    if not target_clean:
        print("\nÜres név nem vizsgálható.")
        return None

    target_segments = df[df["Match_Name_Clean"] == target_clean]
    if target_segments.empty:
        target_segments = df[
            df["Match_Name_Clean"].str.contains(
                target_clean, regex=False, na=False
            )
        ]

    if target_segments.empty:
        print(f"\nNincs találat a megadott névre ('{target_name}').")
        return None

    branch_scores = {b: 0.0 for b in MAIN_BRANCHES}
    branch_anchors = {b: set() for b in MAIN_BRANCHES}
    branch_chroms = {b: set() for b in MAIN_BRANCHES}
    target_names_set = set(target_segments["Match_Name_Clean"].unique())

    anchor_keys = [k for k in known_relatives if k]

    for _, seg in target_segments.iterrows():
        chr_num = seg["Chromosome"]
        start = int(seg["Start Location"])
        end = int(seg["End Location"])

        overlapping = df[
            (df["Chromosome"] == chr_num)
            & (~df["Match_Name_Clean"].isin(target_names_set))
            & (df["Match_Name_Clean"] != "")
            & (df["Start Location"] <= end)
            & (df["End Location"] >= start)
        ]

        for _, other in overlapping.iterrows():
            other_name = other["Match_Name_Clean"]
            matched_anchors = [k for k in anchor_keys if k in other_name]
            if not matched_anchors:
                continue

            other_start = int(other["Start Location"])
            other_end = int(other["End Location"])
            overlap_len = min(end, other_end) - max(start, other_start) + 1
            if overlap_len < min_overlap_bp:
                continue

            cm = other.get("Centimorgans", 0)
            if pd.isna(cm) or float(cm) <= 0:
                continue

            other_len = max(1, other_end - other_start + 1)
            ratio = min(1.0, overlap_len / other_len)
            effective_cm = float(cm) * ratio

            branch_contrib_for_row = {b: 0.0 for b in MAIN_BRANCHES}
            for anchor_key in matched_anchors:
                info = known_relatives[anchor_key]
                branches = info["branches"]
                weight = float(info.get("weight", 1.0))
                split_val = (effective_cm * weight) / len(branches)

                for b in branches:
                    branch_contrib_for_row[b] += split_val
                    branch_anchors[b].add(info.get("display_name", anchor_key))
                    branch_chroms[b].add(str(chr_num))

            for b, val in branch_contrib_for_row.items():
                if val > 0:
                    branch_scores[b] += val

    for b in MAIN_BRANCHES:
        n_anchors = len(branch_anchors[b])
        if n_anchors > 1 and branch_scores[b] > 0:
            branch_scores[b] *= 1.0 + triangulation_bonus * (n_anchors - 1)

    total = sum(branch_scores.values())
    ranking = sorted(branch_scores.items(), key=lambda x: x[1], reverse=True)

    print("\n" + "=" * 65)
    print(f"ELEMZÉSI EREDMÉNY (V3): {target_name.upper()}")
    print("=" * 65)
    print(
        f"{'Ág':20} {'Pontszám':>10} {'Arány':>8} {'Horgonyok':>10} {'Kromoszómák'}"
    )
    print("-" * 65)

    results_rows = []
    for branch, score in ranking:
        pct = (score / total * 100) if total > 0 else 0.0
        anchors_list = sorted(branch_anchors[branch])
        chroms_list = sorted(
            branch_chroms[branch],
            key=lambda x: (0, int(x)) if x.isdigit() else (1, x),
        )
        print(
            f"{branch:20} {score:10.2f} {pct:7.1f}% {len(anchors_list):10d}   {', '.join(chroms_list) if chroms_list else '-'}"
        )
        results_rows.append(
            {
                "target": target_name,
                "branch": branch,
                "score": round(score, 2),
                "probability_pct": round(pct, 1),
                "anchor_count": len(anchors_list),
                "anchors": "; ".join(anchors_list),
                "chromosomes": ", ".join(chroms_list),
            }
        )

    print("-" * 65)
    if total <= 0:
        verdict = (
            "Nem található átfedő DNS szegmens a megadott ismert rokonokkal."
        )
    else:
        top1_branch, top1_score = ranking[0]
        top2_branch, top2_score = ranking[1]
        top1_pct = top1_score / total * 100
        gap_pct = (top1_score - top2_score) / total * 100

        if top1_pct >= 55.0 and gap_pct >= 15.0:
            verdict = f"Legvalószínűbb származási ág: {top1_branch} ({top1_pct:.1f}%)"
        else:
            verdict = (
                f"Bizonytalan / több ág lehetséges — élen: {top1_branch} ({top1_pct:.1f}%) "
                f"és {top2_branch} ({top2_score / total * 100:.1f}%)"
            )

    print(verdict)
    return results_rows


def main():
    print("=" * 55)
    print("  DNS BRANCH TRIANGULATOR V3")
    print("=" * 55)

    csv_file = input("\nAdja meg a CSV fájl elérési útvonalát: ").strip()
    try:
        df = load_data(csv_file)
        print(f"-> CSV fájl sikeresen betöltve ({len(df)} érvényes sor).")
    except Exception as e:
        print(f"\nHiba a fájl betöltése során: {e}")
        return

    known_relatives = add_known_relatives()
    if not known_relatives:
        print(
            "\nNem adtál meg egyetlen ismert rokont sem. A trianguláció leáll."
        )
        return

    all_exports = []

    while True:
        target = input(
            "\nVizsgálandó meccs neve (ENTER = kilépés és mentés): "
        ).strip()
        if not target:
            break

        rows = analyse_match(df, target, known_relatives)
        if rows:
            all_exports.extend(rows)

    if all_exports:
        save_csv = (
            input(
                "\nElmented a vizsgált eredményeket CSV-be (triangulator_v3_eredmenyek.csv)? (i/n): "
            )
            .strip()
            .lower()
        )
        if save_csv in ("i", "y", "igen", "yes"):
            out_path = "triangulator_v3_eredmenyek.csv"
            pd.DataFrame(all_exports).to_csv(
                out_path, index=False, encoding="utf-8-sig"
            )
            print(f"-> Eredmények elmentve: {out_path}")

    print("\nA program leállt.")


if __name__ == "__main__":
    main()
