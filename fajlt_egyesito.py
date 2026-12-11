import glob
import os
import pandas as pd


def merge_csv_files(input_dir=".", output_file="Shared_DNA.csv"):
    """Összefűzi a megadott mappában található összes CSV fájlt egyetlen fájlba."""
    # Megkeressük az összes .csv fájlt a mappában
    search_pattern = os.path.join(input_dir, "*.csv")
    all_files = glob.glob(search_pattern)

    # Kizárjuk a kimeneti fájlt, ha az is a mappában van
    all_files = [
        f for f in all_files if os.path.basename(f) != output_file
    ]

    if not all_files:
        print("❌ Nem található összefűzendő CSV fájl ebben a mappában.")
        return

    print(f"📁 {len(all_files)} db CSV fájl található:")
    for f in all_files:
        print(f"  • {os.path.basename(f)}")

    combined_df_list = []
    encodings = ["utf-8-sig", "utf-8", "iso-8859-2", "cp1250", "latin1"]

    for file in all_files:
        success = False
        for enc in encodings:
            try:
                # Fájl beolvasása, szóközök/idézőjelek letisztítása az oszlopneveknél
                df = pd.read_csv(file, encoding=enc, sep=None, engine="python")
                df.columns = df.columns.str.strip().str.replace('"', "")
                combined_df_list.append(df)
                success = True
                break
            except Exception:
                continue

        if not success:
            print(f"⚠️ Nem sikerült beolvasni: {os.path.basename(file)}")

    if combined_df_list:
        # Egyesítjük a táblázatokat és töröljük az esetleges teljes duplikátum sorokat
        final_df = pd.concat(combined_df_list, ignore_index=True)
        final_df = final_df.drop_duplicates()

        # Mentés a kimeneti fájlba
        final_df.to_csv(output_file, index=False, encoding="utf-8-sig")
        print("\n" + "=" * 50)
        print(
            f"✓ SIKER! Az adatok összefűzve a(z) '{output_file}' fájlba."
        )
        print(f"📊 Összesen {len(final_df)} szegmens adatsor elmentve.")
        print("=" * 50)


if __name__ == "__main__":
    merge_csv_files()