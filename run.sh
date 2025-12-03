#!/bin/bash
z echo "🔧 Instalando dependências..."
pip install -r requirements.txt
echo "🚀 Iniciando dashboard..."
streamlit run main.py
