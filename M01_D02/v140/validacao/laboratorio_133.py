"""Somente no auxiliar. Dados sintéticos para demonstrar decisões, sem inferência."""
from ..padroes_41 import comparar
from ..dominio_41 import RECURSO

def amostra():
    cnpj="00000000000000"
    ente="Exemplo/SP"
    ano="2024"
    texto=(f"{ente} · CNPJ {cnpj}\nExercício consultado: {ano}. Categoria: Ente.\n"
           "Plano Previdenciário\nPlano Financeiro\nBase de cálculo do ente declarada no DRAA (API CADPREV):\n"
           "  Plano Previdenciário: Campo ilustrativo. Norma declarada: Lei Complementar, nº 12, data 12/02/2020, dispositivo: artigo 8.\n"
           "  Plano Financeiro: Campo ilustrativo. Norma declarada: Lei Complementar, nº 12, data 12/02/2020, dispositivo: artigo 8.")
    return dict(cnpj=cnpj,ente=ente,ano=ano,extrato=texto,origem="API CADPREV — https://apicadprev.trabalho.gov.br/"+RECURSO+"?nr_cnpj_entidade="+cnpj+"&dt_exercicio="+ano)

def laboratorio():
    d=amostra()
    testes=[("Completo",d,6),("Sem CNPJ",{k:v for k,v in d.items() if k!="cnpj"},3),
        ("Exercício incompatível",{**d,"ano":"2023"},3),
        ("Planos divergentes",{**d,"extrato":d["extrato"].replace("artigo 8","artigo 9",1)},5)]
    for nome,x,n in testes:
        print("\nExercício simulado ·",nome)
        a,b=comparar(x).values()
        if a!=b or len(a["rota"])!=n or bool(a["alvo"])!=(n==6):
            raise AssertionError("Percurso inesperado · "+nome)
    print("Quatro cenários coincidiram. Nenhuma fonte externa foi consultada.")
