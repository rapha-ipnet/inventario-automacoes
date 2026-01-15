# Diagnóstico

### **📊 Visão Geral da Maturidade (Scorecard)**

A aplicação apresenta um nível de maturidade **Intermediário (Nível 3 \- Definido)**, mas com um perfil desbalanceado: possui funcionalidades avançadas de engenharia cognitiva e controle de acesso, porém sofre com sérias lacunas de **observabilidade** e **registro de auditoria**, operando quase como uma "caixa preta" em termos de logs conversacionais.

* **Score Geral:** **51 / 100 pontos**  
  ---

  ### **🧐 Análise Detalhada por Eixo**

Abaixo, o detalhamento da pontuação de cada eixo, destacando os pontos fortes e as vulnerabilidades críticas.

#### **Eixo 1: Dados e Contexto**

* **Score:** **11 / 20 (55%)**  
* **Status:** A aplicação tem boa higiene no tratamento do dado e recuperação, mas a ingestão ainda é manual/artesanal.  
* **Prós:**  
  * **Rastreabilidade (Nível D):** A aplicação cita com precisão a fonte (arquivo, página, parágrafo), o que gera alta confiança no usuário.  
  * **Busca Semântica (Nível C):** Utiliza vetores para buscar conceitos e não apenas palavras-chave, melhorando a assertividade.  
* **Contras:**  
  * **Ingestão Manual (Nível A):** A conexão com os dados depende de uploads manuais (CSV/Excel) ou chamadas diretas de API, sem um pipeline de dados automatizado ou *Data Lake* intermediário.

  #### **Eixo 2: Arquitetura e Integração**

* **Score:** **11 / 20 (55%)**  
* **Status:** Arquitetura funcional para a escala atual, mas acoplada ao *backend* principal.  
* **Prós:**  
  * **Gestão de Memória (Nível C):** Usa janela deslizante para manter o contexto sem estourar o limite de tokens.  
  * **Proteção (Nível C):** Uso de API Gateway para gerenciar tráfego e *rate limiting*.  
* **Contras:**  
  * **Acoplamento (Nível B):** A lógica de IA reside dentro de um monólito, misturada com outras regras de negócio. Isso dificulta a manutenção e escala independente do módulo de IA.

  #### **Eixo 3: Engenharia Cognitiva e Controle do Modelo**

* **Score:** **12 / 20 (60%)**  
* **Status:** O ponto mais forte da aplicação. Demonstra sofisticação no uso de ferramentas e seleção de modelos.  
* **Prós:**  
  * **Uso de Ferramentas (Nível C):** A IA não apenas conversa, mas executa ações via *Function Calling* (ex: consultar APIs externas).  
  * **Roteamento de Modelos (Nível D):** Existe uma lógica manual que escolhe modelos mais baratos para tarefas simples e modelos potentes para tarefas complexas, otimizando custos.  
* **Contras:**  
  * **Estratégia de Prompt (Nível B):** Ainda baseada em *Few-Shot* e Personas fixas, sem otimização dinâmica ou cadeias de pensamento complexas (*Chain of Thought*) explícitas.

  #### **Eixo 4: Governança e Segurança**

* **Score:** **7 / 20 (35%)** 🚨 **(Ponto de Atenção Crítico)**  
* **Status:** Um paradoxo de segurança: o controle de acesso aos documentos é excelente, mas a auditoria da conversa e a proteção de dados (DLP) são inexistentes.  
* **Prós:**  
  * **Propagação de ACL (Nível D):** A IA respeita as permissões do usuário. Se ele não tem acesso ao arquivo no Drive, a IA não usa esse arquivo na resposta. Isso é excelente.  
* **Contras:**  
  * **Caixa Preta (Nível A):** Não há logs do que foi perguntado ou respondido. Em caso de incidente jurídico, não há rastreabilidade da interação.  
  * **Privacidade (Nível A):** Dados sensíveis são enviados diretamente ao modelo sem anonimização ou filtros de PII (*Personally Identifiable Information*).  
  * **Dependência de Filtros (Nível A):** Confia-se 100% na moderação da OpenAI/Google, sem *guardrails* proprietários para evitar tópicos indesejados.

  #### **Eixo 5: Operação, Observabilidade e FinOps**

* **Score:** **10 / 20 (50%)**  
* **Status:** Boa gestão de custos e resiliência, mas péssima visibilidade técnica (observabilidade).  
* **Prós:**  
  * **Resiliência (Nível D):** Possui *fallback* de modelos. Se o GPT-4 falhar, o sistema chaveia automaticamente para outro modelo, garantindo disponibilidade.  
  * **FinOps (Nível C):** Existe *tagging* de custos, permitindo saber quanto cada centro de custo gastou.  
* **Contras:**  
  * **Cegueira Técnica (Nível A):** A equipe tem pouca visibilidade interna (*tracing*). Se uma resposta demora, não se sabe se a culpa foi do banco vetorial, da API ou da rede.  
  * **Métricas de UX (Nível B):** Mede-se apenas o tempo total, sem percepção real da experiência do usuário.


# Plano de Ação

### **🚀 Oportunidades de Melhoria e Roadmap (Priorizado)**

O foco deve ser mitigar o risco jurídico/operacional da "Caixa Preta" e preparar a arquitetura para escalar.

#### **1\. Curto Prazo (Quick Wins \- Alto Impacto / Baixo Esforço)**

* **Implementar Logs de Auditoria (Eixo 4):**  
  * *Ação:* Criar uma tabela de logs que registre: *Timestamp, UserID, Prompt Enviado, Resposta Gerada, Modelo Usado* e *Tokens Gastos*.  
  * *Benefício:* Resolve o problema da "Caixa Preta" e habilita auditoria futura.  
* **Detecção Básica de PII (Eixo 4):**  
  * *Ação:* Implementar uma biblioteca simples (como Microsoft Presidio ou regex) antes da chamada da API para alertar ou mascarar CPFs e e-mails no prompt.  
  * *Benefício:* Reduz risco de vazamento de dados de clientes.

  #### **2\. Médio Prazo (Estruturação \- Alto Impacto / Médio Esforço)**

* **Desacoplamento da IA (Eixo 2):**  
  * *Ação:* Mover a lógica de IA (Prompts, Chamadas de API, RAG) para um microsserviço dedicado (Python/FastAPI), retirando-a do monólito principal.  
  * *Benefício:* Facilita a manutenção, permite escalar a IA separadamente e testar novos modelos sem risco de quebrar o sistema principal.  
* **Melhoria na Observabilidade (Eixo 5):**  
  * *Ação:* Implementar *Tracing* distribuído (ex: OpenTelemetry ou ferramentas como LangSmith/Arize).  
  * *Benefício:* Permite ver o "raio-x" da requisição e entender onde estão os gargalos de latência.

  #### **3\. Longo Prazo (Evolução \- Alto Esforço / Valor Estratégico)**

* **Pipeline de Ingestão Automática (Eixo 1):**  
  * *Ação:* Substituir o upload manual de CSV por conectores automáticos (ETL) que puxam dados das fontes (CRM/ERP) periodicamente ou em *real-time*.  
  * *Benefício:* Garante que a IA tenha sempre a informação mais atualizada sem esforço humano.


