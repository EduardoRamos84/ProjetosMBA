"""Conferência estática do Bloco 34. Somente biblioteca padrão e leitura de fontes."""
from pathlib import Path
import ast
import json

def inspecionar_34(pasta):
    pasta = Path(pasta)
    arquivo = pasta / "M01_D02_Agente_Previdenciario_v0_140.ipynb"
    caderno = json.loads(arquivo.read_text(encoding="utf-8"))
    celulas = {c.get("id") or c["metadata"]["id"]: "".join(c["source"])
               for c in caderno["cells"]}
    def localizar(texto, nome):
        arvore = ast.parse(texto)
        return next((n for n in ast.walk(arvore)
                     if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == nome), None)
    def fonte(modulo):
        return (pasta / (modulo + ".py")).read_text(encoding="utf-8")
    def exigir(condicao, mensagem):
        if not condicao:
            raise ValueError(mensagem)
    def chama(no, nome):
        return any(isinstance(n, ast.Call) and
                   (getattr(n.func, "id", None) or getattr(n.func, "attr", None)) == nome
                   for n in ast.walk(no))
    mapa = {
        "servir_31": ["montar", "executar_fila", "atendimento_observado"],
        "montagem": ["Montagem"],
        "componentes/fila_atendimento": ["executor_26"],
        "componentes/defesa_atendimento": ["preemptive_pii_mask", "iniciar_controle_28",
            "supervisor_28", "com_controle_28", "vigiar_delegacao_28", "entregar_com_controle_28"],
        "componentes/decisoes": ["preparar_consulta_48", "estudo_do_turno_48"],
        "componentes/consultas": ["geral_ou_reativo_31"],
        "componentes/streaming": ["supervisionar_24", "triar_24"],
        "componentes/equipes": ["delegar_ou_concluir_15", "coordenar_equipe_15", "executar_tarefa_15"],
        "componentes/comunicacao": ["registrar_papeis_22", "identificar_capacidade_22",
            "supervisionar_22", "receber_a2a_22", "complementar_tarefa_22", "reter_falha_22"],
        "componentes/cooperacao": ["supervisionar_19", "cooperar_19", "construir_cooperacao_19",
            "entregas_19", "comparar_fatos_19", "detectar_conflito_19", "arbitro_19",
            "conferir_arbitragem_19", "sintetizar_19"],
        "componentes/conferencia": ["supervisionar_21", "conferir_resposta_21",
            "proxima_leitura_21", "revisar_pela_equipe_21"],
        "componentes/intervencao": ["autorizar_25", "conferir_25", "revisar_conta_25"],
        "governanca": ["delegacao"],
    }
    nos = {}
    for modulo, nomes in mapa.items():
        codigo = fonte(modulo)
        for nome in nomes:
            no = localizar(codigo, nome)
            exigir(no is not None, f"Confira {modulo}.py e a definição {nome}.")
            nos[nome] = no
    for nome in ["b34"] + ["b34" + letra for letra in "abcdefgh"]:
        exigir(nome in celulas, "Seção ausente em " + nome)
    grafo = localizar(celulas["b31f-codigo"], "construir_atendimento_31")
    exigir(grafo is not None, "A montagem da 31F mudou.")
    base = localizar(fonte("componentes/implantacao"),"construir_atendimento_31")
    exigir(base is not None and ast.dump(grafo)==ast.dump(base), "Confira a equivalência entre a 31F e a montagem comum.")
    exigir("b31f-codigo" not in fonte("pacote_31") and "PREV_BLOCO" in fonte("servir_31") and any(
        isinstance(n,ast.Call) and getattr(n.func,"attr",None)=="criar" and n.args
        for n in ast.walk(nos["montar"])), "Confira a montagem do serviço.")
    fluxo = [("supervisor_28", "supervisionar_24"),
             ("supervisionar_24", "supervisionar_22"),
             ("supervisionar_22", "supervisionar_21"),
             ("supervisionar_21", "supervisionar_19"),
             ("supervisionar_19", "preparar_consulta_48"),
             ("detectar_conflito_19", "comparar_fatos_19")]
    for origem, destino in fluxo:
        exigir(chama(nos[origem], destino), f"Reexaminar a ligação {origem} → {destino}.")
    exigir("destino_triagem=comando.goto" in ast.unparse(nos["supervisionar_24"])
           and "destino_triagem" in ast.unparse(nos["triar_24"]), "Reexaminar a ordem da triagem.")
    reg = ast.unparse(nos["registrar_papeis_22"])
    exigir("equipe_normativa_15 if nome == 'AgenteNormativo' else None" in reg,
           "Reexaminar os executores A2A.")
    cooperacao = ast.unparse(nos["construir_cooperacao_19"])
    exigir(all(repr(p) in cooperacao for p in ("cadastro", "normas", "temporal"))
           and "add_edge(especialistas, 'detectar_conflito')" in cooperacao,
           "Reexaminar o encontro dos pareceres.")
    estados = {n.value for n in ast.walk(grafo)
               if isinstance(n, ast.Constant) and isinstance(n.value, str)}
    exigir({"cooperar", "vigiar_delegacao", "enviar_a2a", "entregar",
            "triagem_previdenciaria", "supervisionar_atendimento"} <= estados,
           "Reexaminar os destinos da 31F.")
    return {"módulos": len(mapa), "definições": len(nos), "ligações": len(fluxo),
            "seções": 8, "escopo": "leitura estática, sem execução do atendimento"}

if __name__ == "__main__":
    print(inspecionar_34(Path(__file__).resolve().parents[1]))
