import sys
import os

# Adicionar src ao path
sys.path.append(os.path.join(os.getcwd(), 'src'))

import data_manager as dm

def test_aliases():
    automations = [
        'Kube Detective',
        'Cloud Advisor',
        'Ticket Inteligence',
        'FinOps Insights',
        'Data Services - Agents AI'
    ]
    
    print("Iniciando testes de alias...")
    
    for auto in automations:
        print(f"\nTestando: {auto}")
        
        # 1. Maturidade
        res = dm.get_maturity_results(auto)
        if res:
            print(f"  [OK] Maturidade encontrada (Aplicacao: {res.get('Aplicacao')})")
        else:
            print(f"  [FAIL] Maturidade NÃO encontrada")
            
        # 2. Questionário
        ans = dm.get_questionnaire_answers(auto)
        if ans:
             print(f"  [OK] Questionário encontrado")
        else:
             print(f"  [FAIL] Questionário NÃO encontrado")
             
        # 3. MD
        md = dm.get_action_plan_md(auto)
        if md:
             print(f"  [OK] MD encontrado ({len(md)} bytes)")
        else:
             print(f"  [FAIL] MD NÃO encontrado")

if __name__ == "__main__":
    test_aliases()
