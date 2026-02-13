import pandas as pd
import requests
from datetime import datetime

IMF_BASE = "https://dataservices.imf.org/REST/SDMX_JSON.svc/CompactData"

# Exemple de codes: ils varient selon DSD; garder en "option"
DEFAULT_SERIES = {
    "Brent (IMF)": "PCPS.M.BRENT",  # à vérifier selon la doc IMF
}

def get_imf_pcps(series_code: str, start="2010", end=None):
    """Récupère une série IMF PCPS (SDMX). Renvoie DataFrame [Date, Prix, Serie, Source]."""
    if end is None:
        end = str(datetime.now().year + 1)
    url = f"{IMF_BASE}/{series_code}?startPeriod={start}&endPeriod={end}"
    try:
        r = requests.get(url, timeout=60)
        r.raise_for_status()
        js = r.json()
        obs = js.get("CompactData",{}).get("DataSet",{}).get("Series",{}).get("Obs", [])
        if not obs:
            return pd.DataFrame()
        df = pd.DataFrame(
            [{"Date": o.get("@TIME_PERIOD"), "Prix": float(o.get("@OBS_VALUE"))}
             for o in obs if o.get("@OBS_VALUE") is not None]
        )
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        df = df.dropna(subset=["Date"])
        df["Serie"] = series_code
        df["Source"] = "IMF – PCPS"
        return df
    except Exception as e:
        print(f"[IMF PCPS] Échec ({series_code}): {e}")
        return pd.DataFrame()
