import sys
import os

sys.path.append(os.path.join(os.getcwd(), 'src'))
import data_manager as dm

def verify_updates():
    print("Iniciando verificação de atualizações...\n")
    
    # 1. Verificar nova automação (ID 20)
    print("1. Verificando automação ID 20 (Co-pilot)...")
    df = dm.load_automations()
    copilot = df[df['ID'] == 20]
    
    if not copilot.empty:
        print(f"  [OK] Automação encontrada: {copilot.iloc[0]['Nome da Automação']}")
        name = copilot.iloc[0]['Nome da Automação']
        
        # 2. Verificar Maturidade do ID 20
        res = dm.get_maturity_results(name)
        if res:
             print(f"  [OK] Resultados de maturidade encontrados: {res}")
        else:
             # Tentar pelo ID ou string combinada se necessário, mas o nome deve bastar se o CSV estiver ok
             print(f"  [FAIL] Resultados de maturidade NÃO encontrados para '{name}'")
             
        # 3. Verificar MD do ID 20
        md = dm.get_action_plan_md(name)
        if md:
             print(f"  [OK] Relatório MD encontrado ({len(md)} bytes)")
        else:
             print(f"  [FAIL] Relatório MD NÃO encontrado para '{name}'")
             
    else:
        print("  [FAIL] Automação ID 20 não encontrada no CSV principal.")

    # 4. Verificar updates em outras automações (Ex: ID 13)
    print("\n2. Verificando maturidade para ID 13...")
    res13 = dm.get_maturity_results("13 - disparo de feedback semanal") 
    # O nome no main csv é "Disparo de Feedback Semanal...", no results csv é "13 - disparo de feedback semanal (3)"
    # O match é via contains, então "13" ou "Feedback" deve funcionar, vamos testar o get_maturity_results com ID
    
    res13_by_id = dm.get_maturity_results("13")
    if res13_by_id:
        print(f"  [OK] Maturidade ID 13 encontrada: {res13_by_id.get('Aplicacao')}")
    else:
        print(f"  [FAIL] Maturidade ID 13 NÃO encontrada")

if __name__ == "__main__":
    verify_updates()
