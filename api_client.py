import requests

BASE_URL = "http://localhost:8000"


def get_materials():
    resp = requests.get(f"{BASE_URL}/materials")
    resp.raise_for_status()
    return resp.json()


def get_material(item_id: str):
    resp = requests.get(f"{BASE_URL}/materials/{item_id}")
    if resp.status_code == 404:
        return None
    resp.raise_for_status()
    return resp.json()


def create_material(data: dict):
    """
    data debe usar los mismos nombres de columnas que el CSV (incluyendo espacios),
    por ejemplo:
    {
        "ID": "M001",
        "Short Description": "Simple Wood Wall",
        ...
    }
    """
    resp = requests.post(f"{BASE_URL}/materials", json=data)
    resp.raise_for_status()
    return resp.json()


def update_material(item_id: str, updates: dict):
    """
    updates solo incluye los campos que quieras cambiar.
    """
    resp = requests.put(f"{BASE_URL}/materials/{item_id}", json=updates)
    resp.raise_for_status()
    return resp.json()


def delete_material(item_id: str):
    resp = requests.delete(f"{BASE_URL}/materials/{item_id}")
    resp.raise_for_status()
    return resp.json()
