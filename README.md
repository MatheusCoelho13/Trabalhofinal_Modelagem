# 🇧🇷 Agro & Mineração — Brasil

Dashboard interativo de análise de importação, exportação e mineração do Brasil (2015–2025).

---

## 📊 Sobre o Projeto

Este dashboard apresenta análises detalhadas sobre:
- **Importações e Exportações** do Brasil
- **Produção Agrícola** e Mineração
- **Séries Históricas** de comércio exterior
- **Indicadores Econômicos** por setor

Desenvolvido com [Streamlit](https://streamlit.io/) e dados de COMEXSTAT, UN Comtrade e fontes oficiais.

---

## 🚀 Início Rápido

### Pré-requisitos
- Python 3.8+
- pip

### Instalação

1. **Clone ou abra o repositório:**
   ```bash
   cd "Trabalho_final"
   ```

2. **Crie um ambiente virtual:**
   ```bash
   python -m venv .venv
   ```

3. **Ative o ambiente virtual:**
   
   **Windows (PowerShell/CMD):**
   ```bash
   .venv\Scripts\activate
   ```
   
   **Windows (Git Bash/WSL):**
   ```bash
   source .venv/Scripts/activate
   ```
   
   **Linux/macOS:**
   ```bash
   source .venv/bin/activate
   ```

4. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

### Executar o Dashboard

```bash
streamlit run main.py
```

ou

```bash
./run.sh
```

O dashboard abrirá automaticamente em:  
👉 **http://localhost:8501**

---

## 📂 Estrutura do Projeto

```
Trabalho_final/
├── main.py                      # Aplicação Streamlit principal
├── requirements.txt             # Dependências do projeto
├── run.sh                       # Script para iniciar o dashboard
├── README.md                    # Este arquivo
└── db/
    └── banco_comex_brasil.xlsx  # Dados da análise
```

---

## 📦 Dependências

- **pandas** — Processamento de dados
- **numpy** — Cálculos numéricos
- **matplotlib** — Visualizações gráficas
- **streamlit** — Framework web interativo
- **openpyxl** — Leitura de arquivos Excel
- **xlsxwriter** — Escrita de arquivos Excel

---

## 📈 Visualizações

O dashboard inclui:
- 📊 **Séries históricas** (gráficos de linha)
- 🏆 **Top parceiros comerciais** (gráficos de barras)
- 📋 **Tabelas filtráveis** com dados detalhados
- 🔍 **Filtros interativos** por produto, país e período

---

## 🛠️ Troubleshooting

### Erro: `streamlit: command not found`
Certifique-se de que o ambiente virtual está ativado:
```bash
source .venv/Scripts/activate  # Windows (Git Bash)
# ou
.venv\Scripts\activate         # Windows (PowerShell/CMD)
```

### Erro: Arquivo Excel não encontrado
O arquivo `banco_comex_brasil.xlsx` deve estar na pasta `db/`. Se não existir, você pode fazer upload via interface do dashboard.

### Dependências não instaladas
Reinstale as dependências:
```bash
pip install --upgrade -r requirements.txt
```

---

## 📝 Notas

- Alguns registros são amostrais e devem ser validados com dados oficiais do **COMEXSTAT**, **UN Comtrade**, **IBP** ou **ANP**.
- O dashboard utiliza cache de dados para melhor performance.
- Emojis podem não renderizar corretamente em alguns ambientes (matplotlib + DejaVu Sans).

---

## 👨‍💻 Desenvolvido por

**Matheus Coelho** e **Arthur Dias**

2025 — Trabalho Final de Modelagem 
