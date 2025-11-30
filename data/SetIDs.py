import os
import pandas as pd
from collections import Counter

CSV_FILE = "ESTIMATOR DATA BASE.csv"
UNIT_COLUMN = "Unit"

# Unidades oficiales (las mismas que en la UI)
OFFICIAL_UNITS = ["Each", "SF", "LF", "SY", "CY", "HR", "DAY", "LS"]

# Mapeo de variantes → unidad oficial
UNIT_MAP = {
    # Each
    "each": "Each",
    "ea": "Each",
    "ea.": "Each",
    "unit": "Each",
    "un": "Each",

    # SF
    "sf": "SF",
    "sq ft": "SF",
    "sqft": "SF",
    "ft2": "SF",
    "ft^2": "SF",
    "m2": "SF",   # si manejas m2 aparte, puedes quitar esta
    "sqm": "SF",

    # LF
    "lf": "LF",
    "ln ft": "LF",
    "ln. ft": "LF",
    "linear ft": "LF",
    "linear feet": "LF",

    # SY
    "sy": "SY",
    "sq yd": "SY",
    "sqyd": "SY",

    # CY
    "cy": "CY",
    "cuyd": "CY",
    "cu yd": "CY",
    "cubic yard": "CY",
    "cubic yards": "CY",

    # HR
    "hr": "HR",
    "hrs": "HR",
    "hour": "HR",
    "hours": "HR",

    # DAY
    "day": "DAY",
    "days": "DAY",

    # LS
    "ls": "LS",
    "l.s.": "LS",
    "lump sum": "LS",
    "lump-sum": "LS",
    "global": "LS",
}


def clean_unit_text(raw: str) -> str:
    """Normaliza un string de unidad para hacer match en UNIT_MAP."""
    if not isinstance(raw, str):
        return ""
    s = raw.strip().lower()

    # Unificación de espacios
    s = " ".join(s.split())

    return s


def normalize_units(csv_path=CSV_FILE):
    if not os.path.isfile(csv_path):
        print(f"❌ Archivo no encontrado: {csv_path}")
        return

    df = pd.read_csv(csv_path)

    if UNIT_COLUMN not in df.columns:
        print(f"❌ La columna '{UNIT_COLUMN}' no existe en el CSV.")
        return

    original_units = df[UNIT_COLUMN].fillna("").astype(str)

    normalized_units = []
    changes = 0
    unknown_counter = Counter()

    for u in original_units:
        raw = u.strip()
        if raw == "":
            normalized_units.append("")
            continue

        # Si ya es una unidad oficial, la respetamos
        if raw in OFFICIAL_UNITS:
            normalized_units.append(raw)
            continue

        key = clean_unit_text(raw)

        if key in UNIT_MAP:
            new_u = UNIT_MAP[key]
            if new_u != raw:
                changes += 1
            normalized_units.append(new_u)
        else:
            # No mapeada, la dejamos igual pero la marcamos para reporte
            unknown_counter[raw] += 1
            normalized_units.append(raw)

    df[UNIT_COLUMN] = normalized_units

    df.to_csv(csv_path, index=False, encoding="utf-8", lineterminator="\n")

    print("✅ Normalización de unidades completada.")
    print(f"🔁 Unidades modificadas: {changes}")

    if unknown_counter:
        print("\n⚠️ Unidades NO reconocidas (revisar manualmente o ampliar el mapa):")
        for unit, count in unknown_counter.most_common():
            print(f"  '{unit}'  → {count} vez/veces")
    else:
        print("👌 No quedaron unidades desconocidas.")


if __name__ == "__main__":
    normalize_units()
