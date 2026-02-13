# C:\econ_dashboard\services\storage.py
from pathlib import Path
import pandas as pd
from datetime import datetime

BASE_DIR = Path(r"C:\econ_dashboard")
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"
DATA_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)

def _path(name: str, ext: str):
    name = name if name.endswith(f".{ext}") else f"{name}.{ext}"
    return DATA_DIR / name

def save_df(df: pd.DataFrame, name: str):
    p_parquet = _path(name, "parquet")
    p_csv = _path(name, "csv")
    if df is None or df.empty:
        return {"file": str(p_parquet), "rows": 0, "saved": False}
    df.to_parquet(p_parquet, index=False)
    df.to_csv(p_csv, index=False, encoding="utf-8")
    return {"file": str(p_parquet), "rows": len(df), "saved": True}

def save_xlsx(df: pd.DataFrame, name: str):
    p_xlsx = _path(name, "xlsx")
    if df is None or df.empty:
        return {"file": str(p_xlsx), "rows": 0, "saved": False}
    with pd.ExcelWriter(p_xlsx, engine="openpyxl", mode="w") as w:
        df.to_excel(w, sheet_name="data", index=False)
        meta = pd.DataFrame({"Information": ["Date création","Nb lignes"],
                             "Valeur": [datetime.now().strftime("%Y-%m-%d %H:%M:%S"), len(df)]})
        meta.to_excel(w, sheet_name="meta", index=False)
    return {"file": str(p_xlsx), "rows": len(df), "saved": True}

def load_df(name: str):
    p_parquet = _path(name, "parquet")
    p_csv = _path(name, "csv")
    if p_parquet.exists():
        try:
            return pd.read_parquet(p_parquet)
        except: pass
    if p_csv.exists():
        try:
            return pd.read_csv(p_csv, parse_dates=[c for c in ["Date"] if c in pd.read_csv(p_csv, nrows=0).columns])
        except: pass
    return pd.DataFrame()

def load_all():
    return {
        "commodities": load_df("commodities"),
        "fx":          load_df("fx"),
        "wdi":         load_df("wdi"),
        "rates":       load_df("rates"),
    }

def stamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
