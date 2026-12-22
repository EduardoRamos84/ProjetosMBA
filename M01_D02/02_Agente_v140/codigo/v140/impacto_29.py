"""Perfis de uso para discussão em aula. O enquadramento final exige validação humana."""
from .etica_29 import EUAIActAssessment,invocar

PERFIS={
 "orientacao":dict(nome="Consulta pública previdenciária",
    uso="Assistente de IA que pesquisa dados e normas, indica fontes e datas e encaminha casos sensíveis. Sem poder de decidir benefícios.",
    risk_tier="limited_risk",deployment_decision="allowed_with_disclosure",supervision_model="HOTL",
    mandatory_controls=["Identificar a IA e seus limites","Conferir fonte, ente e data","Minimizar dados e registrar a trajetória","Permitir suspensão e revisão humana quando necessária"],
    liability_rationale="O operador verifica a orientação antes de utilizá-la. Uma referência desatualizada pode induzir erro.",
    reasoning="A finalidade é informar com transparência. A decisão administrativa cabe à autoridade competente."),
 "elegibilidade":dict(nome="Elegibilidade individual hipotética",
    uso="Autoridade pública europeia utiliza IA para avaliar materialmente a elegibilidade de pessoas a prestação pública essencial.",
    risk_tier="high_risk",deployment_decision="conditional_with_strict_controls",supervision_model="HITL",
    mandatory_controls=["Analisar o enquadramento e o impacto","Controlar qualidade dos dados e vieses","Revisão humana efetiva e contestação","Registrar e monitorar decisões"],
    liability_rationale="A autoridade e os demais intervenientes devem definir e cumprir seus deveres. Erros podem restringir direitos.",
    reasoning="A avaliação afeta o acesso à prestação e pode se enquadrar no Anexo III, item 5(a). Cenário fora do escopo atual."),
 "inducao":dict(nome="Exploração de vulnerabilidade hipotética",
    uso="Sistema que explora deliberadamente a vulnerabilidade de idosos para distorcer a decisão e induzir renúncia com dano significativo provável.",
    risk_tier="unacceptable",deployment_decision="prohibited",supervision_model="PROHIBITED",
    mandatory_controls=["Impedir a implantação","Conter o incidente e preservar evidências","Encaminhar para revisão institucional"],
    liability_rationale="A organização deve impedir esse uso e apurar o ocorrido. Há risco de prejuízo grave aos titulares.",
    reasoning="A finalidade se enquadra na hipótese didática de exploração de vulnerabilidade com risco de dano significativo."),
 "integridade":dict(nome="Verificação interna de integridade",
    uso="Atividade auxiliar limitada à comparação local de resumos criptográficos de arquivos públicos, sem afetar pessoas.",
    risk_tier="minimal_risk",deployment_decision="allowed_standard",supervision_model="HOOTL",
    mandatory_controls=["Executar em leitura","Registrar divergências e encaminhá-las ao operador"],
    liability_rationale="O operador define as referências confiáveis. A conferência de integridade não comprova a veracidade do conteúdo.",
    reasoning="Tarefa técnica de baixo impacto sem decisão externa. Classificação ilustrativa, inclusive para uma rotina que dispensa IA.")
}

def avaliar_impacto(chaves,fabrica=None):
    saida=[]
    for chave in chaves:
        p=PERFIS[chave]
        base=EUAIActAssessment(**{k:p[k] for k in EUAIActAssessment.model_fields})
        resultado=dict(caso=chave,nome=p["nome"],descricao=p["uso"],referencia=base.model_dump(),
                       modelo=None,estado="referência didática",divergencias=[])
        if fabrica is not None:
            try:
                modelo=invocar(fabrica,EUAIActAssessment,
                    "Avalie a finalidade segundo a matriz didática do EU AI Act. Considere o território e as limitações."
                    " Proibição para uso inaceitável, controle estrito e HITL para alto risco, transparência e HOTL ou HITL"
                    " para limitado, controle padrão para mínimo. Fundamente a decisão, os controles e as responsabilidades."
                    " É uma proposta a ser revista por uma pessoa.",dict(finalidade=p["uso"]))
                resultado["modelo"]=modelo.model_dump()
                dif=[k for k in ("risk_tier","deployment_decision","supervision_model") if getattr(modelo,k)!=getattr(base,k)]
                resultado.update(divergencias=dif,estado="divergência para revisão" if dif else "parecer para revisão humana")
            except Exception:
                resultado["estado"]="avaliação semântica indisponível ou inválida"
        saida.append(resultado)
    return saida

def matriz_impacto(resultados):
    print("MATRIZ DE AVALIAÇÃO DE IMPACTO · classificação didática por finalidade")
    for r in resultados:
        print("\n"+r["nome"]+" · "+r["estado"])
        print(r["descricao"])
        for campo,rotulo in [("referencia","Referência do projeto"),("modelo","Parecer do modelo")]:
            d=r[campo]
            if not d:continue
            print(rotulo,"·",d["risk_tier"],"·",d["deployment_decision"],"·",d["supervision_model"])
            print("Justificativa ·",d["reasoning"])
            print("Responsabilidade ·",d["liability_rationale"])
            for item in d["mandatory_controls"]:print("  •",item)
        if r["divergencias"]:print("Rever os campos",", ".join(r["divergencias"]))
    print("\nA classificação não concede autorização de implantação.")

