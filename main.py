from fastapi import FastAPI, HTTPException
from pathlib import Path
from typing import Dict, List
import csv

app = FastAPI()

# Ruta base del proyecto
BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "ESTIMATOR DATA BASE.csv"  # <- ajusta el nombre si hace falta


def get_fieldnames() -> List[str]:
    """Lee solo el header del CSV y devuelve la lista de columnas."""
    with DATA_FILE.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            raise RuntimeError("El CSV no tiene encabezados (fieldnames).")
        return reader.fieldnames


def read_all_rows() -> List[Dict[str, str]]:
    """Lee todas las filas del CSV como lista de dicts."""
    with DATA_FILE.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        return list(reader)


def write_all_rows(rows: List[Dict[str, str]]) -> None:
    """Sobrescribe el CSV completo respetando el orden de columnas."""
    fieldnames = get_fieldnames()
    with DATA_FILE.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            # Nos aseguramos de que todas las columnas existan
            clean_row = {col: row.get(col, "") for col in fieldnames}
            writer.writerow(clean_row)


@app.get("/ping")
def ping():
    return {"status": "ok", "message": "NGM Hub API is alive"}


@app.get("/hello")
def hello(name: str = "Chief"):
    return {"message": f"Hello, {name}. Your NGM Hub is online."}


@app.get("/materials")
def list_materials():
    """Devuelve todos los materiales del CSV."""
    return read_all_rows()


@app.get("/materials/{item_id}")
def get_material(item_id: str):
    """Devuelve un solo material por ID."""
    rows = read_all_rows()
    for row in rows:
        if row.get("ID") == item_id:
            return row
    raise HTTPException(status_code=404, detail=f"Item with ID '{item_id}' not found")


@app.post("/materials")
def create_material(material: Dict[str, str]):
    """
    Crea un nuevo material.
    Requiere al menos el campo 'ID'.
    """
    rows = read_all_rows()
    new_id = material.get("ID")

    if not new_id:
        raise HTTPException(status_code=400, detail="Field 'ID' is required")

    # Validar que no exista el mismo ID
    if any(r.get("ID") == new_id for r in rows):
        raise HTTPException(status_code=409, detail=f"Item with ID '{new_id}' already exists")

    fieldnames = get_fieldnames()
    new_row = {col: material.get(col, "") for col in fieldnames}
    rows.append(new_row)
    write_all_rows(rows)

    return {"status": "ok", "created": new_row}


@app.put("/materials/{item_id}")
def update_material(item_id: str, updates: Dict[str, str]):
    """
    Actualiza un material existente.
    Solo sobreescribe las columnas incluidas en 'updates'.
    El ID se toma del path (item_id).
    """
    rows = read_all_rows()
    found = False
    fieldnames = get_fieldnames()

    for row in rows:
        if row.get("ID") == item_id:
            found = True
            for key, value in updates.items():
                if key in fieldnames and key != "ID":  # no cambiamos el ID
                    row[key] = value
            break

    if not found:
        raise HTTPException(status_code=404, detail=f"Item with ID '{item_id}' not found")

    write_all_rows(rows)
    return {"status": "ok", "updated_id": item_id}


@app.delete("/materials/{item_id}")
def delete_material(item_id: str):
    """Elimina un material por ID."""
    rows = read_all_rows()
    new_rows = [r for r in rows if r.get("ID") != item_id]

    if len(new_rows) == len(rows):
        raise HTTPException(status_code=404, detail=f"Item with ID '{item_id}' not found")

    write_all_rows(new_rows)
    return {"status": "ok", "deleted_id": item_id}
