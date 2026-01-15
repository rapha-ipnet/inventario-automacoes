import pandas as pd
import os

# Caminhos dos arquivos (ajustados para serem relativos ou absolutos conforme ambiente)
# Assumindo que o script roda da raiz do projeto ou que os caminhos são relativos à raiz
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_DIR = os.path.join(BASE_DIR, 'database')
INDEX_DIR = os.path.join(BASE_DIR, 'index')
ASSESSMENT_DIR = os.path.join(BASE_DIR, 'assessment')
MATURITY_REPORTS_DIR = os.path.join(ASSESSMENT_DIR, 'Relatórios de Maturidade')

MAIN_INVENTARIO_PATH = os.path.join(DB_DIR, 'main-inventario.csv')
INDEX_PATH = os.path.join(INDEX_DIR, 'Inventário de Automações _ Completo - Index.csv')
MATURITY_RESULTS_PATH = os.path.join(ASSESSMENT_DIR, 'resultados_questionario_maturidade.csv')
QUESTIONNAIRE_PATH = os.path.join(ASSESSMENT_DIR, 'questionario-por-automação.csv')

# Mapeamento de Automações que compartilham o mesmo resultado (Many-to-One)
ALIAS_MAPPING = {
    'Kube Detective': 'AI OPS',
    'Cloud Advisor': 'AI OPS',
    'Ticket Inteligence': 'AI OPS',
    'FinOps Insights': 'AI OPS',
    'Data Services - Agents AI': 'AI OPS'
}

def load_automations():
    """Carrega o inventário principal de automações."""
    try:
        df = pd.read_csv(MAIN_INVENTARIO_PATH)
        return df
    except Exception as e:
        print(f"Erro ao carregar automações: {e}")
        return pd.DataFrame()

def save_automations(df):
    """Salva o DataFrame de automações de volta no CSV."""
    try:
        df.to_csv(MAIN_INVENTARIO_PATH, index=False)
        return True
    except Exception as e:
        print(f"Erro ao salvar automações: {e}")
        return False

def load_index_options():
    """Carrega as opções do Index para preencher dropdowns."""
    try:
        df = pd.read_csv(INDEX_PATH)
        return df
    except Exception as e:
        print(f"Erro ao carregar index: {e}")
        return pd.DataFrame()

def get_maturity_results(automation_name_or_id):
    """Busca o resultado de maturidade para uma automação específica."""
    try:
        # Verificar alias
        search_term = str(automation_name_or_id)
        if search_term in ALIAS_MAPPING:
            search_term = ALIAS_MAPPING[search_term]

        df = pd.read_csv(MATURITY_RESULTS_PATH)
        # O CSV de maturidade tem uma coluna 'Aplicacao' que parece conter "ID - Nome".
        # Vamos tentar filtrar por string contains.
        # Ajuste conforme o padrão real dos dados.
        match = df[df['Aplicacao'].astype(str).str.contains(search_term, case=False, na=False, regex=False)]
        if not match.empty:
            return match.iloc[0].to_dict()
        return None
    except Exception as e:
        print(f"Erro ao carregar resultados de maturidade: {e}")
        return None

def get_questionnaire_answers(automation_name_or_id):
    """Busca as respostas do questionário para uma automação."""
    try:
        # Verificar alias
        search_term = str(automation_name_or_id)
        if search_term in ALIAS_MAPPING:
            search_term = ALIAS_MAPPING[search_term]

        df = pd.read_csv(QUESTIONNAIRE_PATH)
        # A coluna da aplicação é "ID ou Nome da aplicação a ser avaliada"
        col_name = "ID ou Nome da aplicação a ser avaliada"
        if col_name in df.columns:
            match = df[df[col_name].astype(str).str.contains(search_term, case=False, na=False, regex=False)]
            if not match.empty:
                return match.iloc[0].to_dict()
        return None
    except Exception as e:
        print(f"Erro ao buscar respostas do questionário: {e}")
        return None

def get_action_plan_md(automation_name):
    """Lê o arquivo Markdown do plano de ação correspondente."""
    # O nome do arquivo pode variar, vamos tentar encontrar um arquivo que contenha o nome da automação
    try:
        # Verificar alias
        search_term = automation_name
        if search_term in ALIAS_MAPPING:
            search_term = ALIAS_MAPPING[search_term]

        if not os.path.exists(MATURITY_REPORTS_DIR):
            return "Diretório de relatórios não encontrado."
        
        # Verificar alias
        search_term = automation_name
        if search_term in ALIAS_MAPPING:
            search_term = ALIAS_MAPPING[search_term]

        for filename in os.listdir(MATURITY_REPORTS_DIR):
            if search_term.lower() in filename.lower() and filename.endswith('.md'):
                full_path = os.path.join(MATURITY_REPORTS_DIR, filename)
                with open(full_path, 'r', encoding='utf-8') as f:
                    return f.read()
        return None
    except Exception as e:
        print(f"Erro ao ler plano de ação: {e}")
        return None

def check_artifacts_status(df_automations):
    """
    Verifica a existência de artefatos (Questionário, Maturidade, MD) para cada automação.
    Retorna o DataFrame enriquecido com colunas booleanas.
    """
    # Carregar CSVs de referência para memória para checagem rápida
    try:
        df_maturity = pd.read_csv(MATURITY_RESULTS_PATH)
        df_quest = pd.read_csv(QUESTIONNAIRE_PATH)
    except:
        df_maturity = pd.DataFrame()
        df_quest = pd.DataFrame()
    
    reports_files = []
    if os.path.exists(MATURITY_REPORTS_DIR):
        reports_files = [f.lower() for f in os.listdir(MATURITY_REPORTS_DIR)]

    has_maturity_list = []
    has_questionnaire_list = []
    has_md_list = []

    for _, row in df_automations.iterrows():
        name = str(row['Nome da Automação'])
        pid = str(row['ID'])
        
        # Resolver Alias
        search_term_name = ALIAS_MAPPING.get(name, name)
        search_term_id = ALIAS_MAPPING.get(pid, pid) # ID não costuma ser chave no alias, mas por garantia
        
        # 1. Maturidade
        # Busca aproximada parecida com get_maturity_results
        # Se ALIAS, busca pelo alias
        term = search_term_name
        match_mat = False
        if not df_maturity.empty:
            match_mat = df_maturity['Aplicacao'].astype(str).str.contains(term, case=False, na=False, regex=False).any()
            if not match_mat:
                 match_mat = df_maturity['Aplicacao'].astype(str).str.contains(pid, case=False, na=False, regex=False).any()
        has_maturity_list.append(match_mat)

        # 2. Questionário
        match_quest = False
        col_q = "ID ou Nome da aplicação a ser avaliada"
        if not df_quest.empty and col_q in df_quest.columns:
             match_quest = df_quest[col_q].astype(str).str.contains(term, case=False, na=False, regex=False).any()
             if not match_quest:
                 match_quest = df_quest[col_q].astype(str).str.contains(pid, case=False, na=False, regex=False).any()
        has_questionnaire_list.append(match_quest)

        # 3. MD
        match_md = False
        for f in reports_files:
            if term.lower() in f and f.endswith('.md'):
                match_md = True
                break
        has_md_list.append(match_md)

    df_automations['Tem Assessment?'] = has_questionnaire_list
    df_automations['Tem Pontuação?'] = has_maturity_list
    df_automations['Tem Plano de Ação?'] = has_md_list
    
    return df_automations

def get_unique_values(df, column):
    """Retorna valores únicos de uma coluna, filtrando nulos e vazios."""
    if column in df.columns:
        return [x for x in df[column].dropna().unique() if x != '']
    return []
