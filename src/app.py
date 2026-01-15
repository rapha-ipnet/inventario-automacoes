import streamlit as st
import pandas as pd
import data_manager as dm
import plotly.graph_objects as go

# Configuração da página
st.set_page_config(page_title="Inventário de Automações", layout="wide")

# Custom CSS
st.markdown("""
<style>
    .main-header { font-size: 2.5rem; color: #4B4B4B; }
    .stDataFrame { width: 100%; }
</style>
""", unsafe_allow_html=True)

def main():
    # Inicializar Session State para Navegação
    if 'page' not in st.session_state:
        st.session_state.page = 'home'
    if 'selected_id' not in st.session_state:
        st.session_state.selected_id = None

    # Header
    st.title("🤖 Inventário de Automações")

    # Carregar dados
    df_automations = dm.load_automations()
    df_index = dm.load_index_options()

    if df_automations.empty:
        st.error("Não foi possível carregar o inventário de automações.")
        return

    # Enriquecer dados com status de artefatos
    df_automations = dm.check_artifacts_status(df_automations)

    # Roteamento
    if st.session_state.page == 'home':
        render_home_page(df_automations, df_index)
    elif st.session_state.page == 'details':
        if st.session_state.selected_id is not None:
            # Encontrar automação pelo ID
            selected = df_automations[df_automations['ID'] == st.session_state.selected_id]
            if not selected.empty:
                render_automation_details(selected.iloc[0], df_automations, df_index)
            else:
                st.error("Automação não encontrada.")
                if st.button("Voltar"):
                    st.session_state.page = 'home'
                    st.rerun()
        else:
             st.session_state.page = 'home'
             st.rerun()

def render_home_page(df, df_index):
    # --- Sidebar Filtros ---
    st.sidebar.header("Filtros")
    
    # Filtro de Texto
    search_term = st.sidebar.text_input("Buscar por Nome/ID", "")
    
    # Filtros de Documentação
    st.sidebar.subheader("Documentação")
    filter_assessment = st.sidebar.checkbox("Com Assessment Respondido")
    filter_score = st.sidebar.checkbox("Com Pontuação/Maturidade")
    filter_plan = st.sidebar.checkbox("Com Diagnóstico/Plano")
    
    # Filtros de Colunas (Ex: Status, Area)
    st.sidebar.subheader("Categorias")
    
    # Helper safe unique
    unique_areas = dm.get_unique_values(df_index, 'Grandes Áreas') if not df_index.empty else df['Grande Área'].unique()
    selected_areas = st.sidebar.multiselect("Grande Área", unique_areas)
    
    unique_status = dm.get_unique_values(df_index, 'Status Operacional') if not df_index.empty else df['Status Operacional'].unique()
    selected_status = st.sidebar.multiselect("Status Operacional", unique_status)

    # --- Aplicação dos Filtros ---
    filtered_df = df.copy()
    
    if search_term:
        filtered_df = filtered_df[
            filtered_df['Nome da Automação'].astype(str).str.contains(search_term, case=False) | 
            filtered_df['ID'].astype(str).str.contains(search_term, case=False)
        ]
    
    if filter_assessment:
        filtered_df = filtered_df[filtered_df['Tem Assessment?'] == True]
        
    if filter_score:
        filtered_df = filtered_df[filtered_df['Tem Pontuação?'] == True]
        
    if filter_plan:
        filtered_df = filtered_df[filtered_df['Tem Plano de Ação?'] == True]
        
    if selected_areas:
        filtered_df = filtered_df[filtered_df['Grande Área'].isin(selected_areas)]
        
    if selected_status:
        filtered_df = filtered_df[filtered_df['Status Operacional'].isin(selected_status)]

    # --- Botão Nova Automação ---
    if st.sidebar.button("+ Nova Automação"):
        st.session_state.page = 'new_automation'
        st.rerun()

    # --- Exibição da Tabela ---
    st.subheader(f"Lista de Automações ({len(filtered_df)})")
    
    # Configurar colunas para exibição
    # Ocultar colunas muito longas ou técnicas se necessário, mas exibir as booleanas para feedback visual
    display_cols = [
        'ID', 'Nome da Automação', 'Grande Área', 'Status Operacional', 
        'Criticidade do Negócio', 'Tem Assessment?', 'Tem Pontuação?', 'Tem Plano de Ação?'
    ]
    
    # Usar st.dataframe com on_select (Streamlit 1.35+)
    event = st.dataframe(
        filtered_df[display_cols],
        use_container_width=True,
        hide_index=True,
        on_select="rerun",
        selection_mode="single-row"
    )
    
    if event.selection.rows:
        row_idx = event.selection.rows[0]
        # Pegar ID da linha selecionada no dataframe filtrado
        # CUIDADO: row_idx é o indice visual, precisamos pegar o indice real ou valor da coluna ID
        # filtered_df.iloc[row_idx] deve funcionar pois filtered_df é o que foi renderizado
        selected_row = filtered_df.iloc[row_idx]
        st.session_state.selected_id = selected_row['ID']
        st.session_state.page = 'details'
        st.rerun()

def render_automation_details(automation, df_automations, df_index):
    # Botão de Voltar
    if st.button("⬅️ Voltar para Lista"):
        st.session_state.page = 'home'
        st.session_state.selected_id = None
        st.rerun()
        
    st.header(f"{automation['Nome da Automação']}")
    st.caption(f"ID: {automation['ID']}")
    
    tabs = st.tabs(["Visão Geral", "Maturidade", "Questionário", "Diagnóstico", "Plano de Ação"])
    
    with tabs[0]: render_overview_tab(automation, df_automations, df_index)
    with tabs[1]: render_maturity_tab(automation)
    with tabs[2]: render_questionnaire_tab(automation)
    
    # Carregar conteúdo MD
    md_content = dm.get_action_plan_md(automation['Nome da Automação'])
    if not md_content: md_content = ""

    diagnostico_content = ""
    plano_acao_content = ""

    if md_content:
        parts = md_content.split("# Plano de Ação")
        if len(parts) > 1:
            diagnostico_content = parts[0]
            plano_acao_content = "# Plano de Ação" + parts[1]
        elif "# Diagnóstico" in md_content:
            diagnostico_content = md_content
        else:
            plano_acao_content = md_content

    with tabs[3]: render_markdown_tab(diagnostico_content, "Nenhum diagnóstico encontrado.")
    with tabs[4]: render_markdown_tab(plano_acao_content, "Nenhum plano de ação encontrado.")

# --- Funções de Renderização de Abas (reaproveitadas do código anterior, com pequenas limpezas) ---
# ... (Manter código de render_overview_tab, render_maturity_tab, render_questionnaire_tab, render_markdown_tab)
# Apenas garantir que render_new_automation_form também atualize o session state corretamente

def render_new_automation_form(df_automations, df_index):
    if st.button("Cancelar"):
        st.session_state.page = 'home'
        st.rerun()
        
    st.header("Nova Automação")
    with st.form("new_automation_form"):
        # ... (Campos do form iguais ao anterior)
        # Ao apenas copiar, verificar imports
        col1, col2 = st.columns(2)
        with col1:
            nome = st.text_input("Nome da Automação")
            grande_area = st.selectbox("Grande Área", dm.get_unique_values(df_index, 'Grandes Áreas'))
            sub_area = st.selectbox("Sub-Área", dm.get_unique_values(df_index, 'Sub-Áreas'))
            business_owner = st.text_input("Business Owner")
            tech_owner = st.text_input("Technical Owner")
        with col2:
            tecnologia = st.text_input("Tecnologia Principal")
            dados_mersiveis = st.selectbox("Dados Sensíveis?", dm.get_unique_values(df_index, 'Dados Sensíveis'))
            criticidade = st.selectbox("Criticidade", dm.get_unique_values(df_index, 'Criticidade do Negócio'))
            status_risco = st.selectbox("Status de Risco", dm.get_unique_values(df_index, 'Status de Risco'))
            status_operacional = st.selectbox("Status Operacional", dm.get_unique_values(df_index, 'Status Operacional'))

        submitted = st.form_submit_button("Criar Automação")
        if submitted:
            if not nome:
                st.error("Obrigatório nome")
            else:
                new_id = df_automations['ID'].max() + 1 if not df_automations.empty else 1
                new_row = {
                    'ID': new_id, 'Nome da Automação': nome, 'Grande Área': grande_area, 'Sub-Área': sub_area,
                    'Business Owner (Dono da Dor)': business_owner, 'Technical Owner (Maker/Sustentação)': tech_owner,
                    'Tecnologia Principal': tecnologia, 'Dados Sensíveis?': dados_mersiveis,
                    'Criticidade do Negócio': criticidade, 'Status de Risco (Gov)': status_risco,
                    'Status Operacional': status_operacional
                }
                df_new = pd.DataFrame([new_row])
                df_updated = pd.concat([df_automations, df_new], ignore_index=True)
                if dm.save_automations(df_updated):
                    st.success("Criado!")
                    st.session_state.page = 'home' # Voltar pra home
                    st.rerun()

# --- Funções auxiliares copiadas para contexto ---
def render_markdown_tab(content, empty_message):
    if content and content.strip():
        st.markdown(content)
    else:
        st.info(empty_message)

def render_overview_tab(automation, df_automations, df_index):
    st.subheader("Dados Cadastrais")
    with st.form(f"edit_form_{automation['ID']}"):
        col1, col2 = st.columns(2)
        def get_index_or_default(options, current_value):
            options = [str(x) for x in options if pd.notna(x)]
            current_value = str(current_value) if pd.notna(current_value) else ""
            if current_value in options: return options.index(current_value)
            return 0

        with col1:
             nome = st.text_input("Nome da Automação", value=automation['Nome da Automação'])
             opts_area = dm.get_unique_values(df_index, 'Grandes Áreas')
             grande_area = st.selectbox("Grande Área", opts_area, index=get_index_or_default(opts_area, automation['Grande Área']))
             opts_sub = dm.get_unique_values(df_index, 'Sub-Áreas')
             sub_area = st.selectbox("Sub-Área", opts_sub, index=get_index_or_default(opts_sub, automation['Sub-Área']))
             business_owner = st.text_input("Business Owner", value=automation.get('Business Owner (Dono da Dor)', ''))
             tech_owner = st.text_input("Technical Owner", value=automation.get('Technical Owner (Maker/Sustentação)', ''))
        with col2:
             tecnologia = st.text_input("Tecnologia Principal", value=automation.get('Tecnologia Principal', ''))
             opts_dados = dm.get_unique_values(df_index, 'Dados Sensíveis')
             dados_sensiveis = st.selectbox("Dados Sensíveis?", opts_dados, index=get_index_or_default(opts_dados, automation.get('Dados Sensíveis?', '')))
             opts_crit = dm.get_unique_values(df_index, 'Criticidade do Negócio')
             criticidade = st.selectbox("Criticidade", opts_crit, index=get_index_or_default(opts_crit, automation.get('Criticidade do Negócio', '')))
             opts_risco = dm.get_unique_values(df_index, 'Status de Risco')
             status_risco = st.selectbox("Status de Risco", opts_risco, index=get_index_or_default(opts_risco, automation.get('Status de Risco (Gov)', '')))
             opts_oper = dm.get_unique_values(df_index, 'Status Operacional')
             status_operacional = st.selectbox("Status Operacional", opts_oper, index=get_index_or_default(opts_oper, automation.get('Status Operacional', '')))

        submitted = st.form_submit_button("Salvar Alterações")
        if submitted:
            # Update logic
            df_automations.loc[df_automations['ID'] == automation['ID'], 'Nome da Automação'] = nome
            df_automations.loc[df_automations['ID'] == automation['ID'], 'Grande Área'] = grande_area
            df_automations.loc[df_automations['ID'] == automation['ID'], 'Sub-Área'] = sub_area
            df_automations.loc[df_automations['ID'] == automation['ID'], 'Business Owner (Dono da Dor)'] = business_owner
            df_automations.loc[df_automations['ID'] == automation['ID'], 'Technical Owner (Maker/Sustentação)'] = tech_owner
            df_automations.loc[df_automations['ID'] == automation['ID'], 'Tecnologia Principal'] = tecnologia
            df_automations.loc[df_automations['ID'] == automation['ID'], 'Dados Sensíveis?'] = dados_sensiveis
            df_automations.loc[df_automations['ID'] == automation['ID'], 'Criticidade do Negócio'] = criticidade
            df_automations.loc[df_automations['ID'] == automation['ID'], 'Status de Risco (Gov)'] = status_risco
            df_automations.loc[df_automations['ID'] == automation['ID'], 'Status Operacional'] = status_operacional
            
            if dm.save_automations(df_automations):
                st.success("Salvo!")
                st.rerun()
            else:
                st.error("Erro ao salvar.")

def render_maturity_tab(automation):
    st.subheader("Análise de Maturidade")
    # Buscar resultados (mesma lógica)
    results = dm.get_maturity_results(str(automation['ID']))
    if not results: results = dm.get_maturity_results(automation['Nome da Automação'])

    if results:
        categories = ['Dados e Contexto', 'Arquitetura e Integração', 'Eng. Cognitiva e Controle', 'Governança e Segurança', 'Operação e FinOps']
        values = []
        for i in range(1, 6):
            for col in results.keys():
                if f'Eixo {i}' in col: values.append(results[col])
        
        if len(values) == 5:
            fig = go.Figure(data=go.Scatterpolar(r=values, theta=categories, fill='toself'))
            fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 20])), showlegend=False)
            st.plotly_chart(fig)
            
            st.write("### Pontuação por Eixo")
            col1, col2, col3, col4, col5 = st.columns(5)
            cols = [col1, col2, col3, col4, col5]
            MAX_SCORE = 20
            for i, (cat, val) in enumerate(zip(categories, values)):
                percentage = (val / MAX_SCORE) * 100
                cols[i].metric(cat, f"{val}/{MAX_SCORE} ({percentage:.0f}%)")
        else:
            st.warning("Dados incompletos.")
    else:
        st.info("Sem avaliação.")

def render_questionnaire_tab(automation):
    st.subheader("Respostas do Questionário")
    answers = dm.get_questionnaire_answers(str(automation['ID']))
    if not answers: answers = dm.get_questionnaire_answers(automation['Nome da Automação'])
    if answers:
        for key, value in answers.items():
            if key not in ['Carimbo de data/hora', 'Endereço de e-mail', 'ID ou Nome da aplicação a ser avaliada']:
                with st.expander(key): st.write(value)
    else:
        st.info("Não respondido.")

if __name__ == "__main__":
    main()
