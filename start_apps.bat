@echo off
start cmd /k "python run_dashboard.py"
start cmd /k "python -m streamlit run main.py"
start cmd /k "python app.py"

echo Applications lancées !