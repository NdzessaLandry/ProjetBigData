from pathlib import Path

def app_title():
    logo_path = Path(r"C:\econ_dashboard\assets\minepat_logo.png")
    if logo_path.exists():
        return "MINEPAT – Tableau de bord économique"
    return "MINEPAT – Tableau de bord économique"
