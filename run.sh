#!/bin/bash
echo "🔧 Instalando dependências..."
pip install -r requirements.txt
echo "🚀 Iniciando dashboard..."
streamlit run app.py
