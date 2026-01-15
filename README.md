# Inventário de Automações

Plataforma de gestão de inventário de automações, desenvolvida com Python e Streamlit. Este sistema permite listar, buscar, editar e criar automações, além de visualizar diagnósticos de maturidade e planos de ação.

## 📋 Pré-requisitos

- Python 3.9 ou superior
- Pip (Gerenciador de pacotes do Python)

## 🚀 Instalação

1. **Clone o repositório:**
   ```bash
   git clone https://github.com/rapha-ipnet/inventario-automacoes.git
   cd inventario-automacoes
   ```

2. **Crie um ambiente virtual (Recomendado):**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # No Windows: .venv\Scripts\activate
   ```

3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

## ▶️ Como Executar

Para iniciar a aplicação, execute o seguinte comando no terminal:

```bash
streamlit run src/app.py
```

O navegador abrirá automaticamente no endereço `http://localhost:8501`.

## 📂 Estrutura do Projeto

- `src/`: Código fonte da aplicação (`app.py` e `data_manager.py`).
- `database/`: Arquivos CSV com os dados das automações.
- `assessment/`: Relatórios de maturidade e questionários.
    - `Relatórios de Maturidade/`: Arquivos `.md` com diagnósticos detalhados.
- `index/`: Arquivos auxiliares para preenchimento de formulários (dropdowns).

## ✨ Funcionalidades

- **Listagem e Busca:** Filtros avançados por status de documentação, área e status operacional.
- **Detalhes da Automação:** Visão completa com abas para Maturidade, Questionário, Diagnóstico e Plano de Ação.
- **Edição:** Atualize informações cadastrais diretamente pela interface.
- **Maturidade:** Visualização gráfica (Radar Chart) da pontuação por eixos.

---
Desenvolvido para gestão interna de automações e assessments.
