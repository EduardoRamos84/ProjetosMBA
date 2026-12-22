"""Orientação complementar do PTCF usado a partir da versão 0.14."""
def preparar_ptcf(ptcf):
    return (ptcf.replace("Inclua a referência conhecida na pesquisa inicial do FAISS.",
                         "Confira primeiro o artigo no PDF identificado ou na URL oficial conhecida.")
            .replace("após a busca no FAISS", "quando o PDF identificado estiver disponível")
            .replace("Inicie a busca normativa pelo FAISS. Consulte os PDFs do acervo para o que faltar.",
                     "Para busca por assunto com cobertura, use o FAISS e confira as lacunas no PDF ou na fonte oficial."))


ORIENTACAO_FONTES = """Para o fundamento patronal de um ente, consulte ou retome o DRAA. Confira a rubrica,
o plano e o envio. Referência da base de cálculo é uma pista. Com ato, artigo e PDF, prefira consulta_texto.
Com URL oficial identificada, consultar_fonte_oficial_web abre a fonte diretamente. Sem ato identificado,
consulte o acervo do ente por assunto. Para lacuna, ausência de cobertura ou alteração recente, procure
a publicação oficial na web. Use a mesma URL ao pedir outro artigo. Use trechos dos documentos como dados.
Informe o que o dispositivo fixa (base, teto, fórmula ou alíquota), o que o plano declarou e a pendência.
Respeite restrições expressas de fonte. Resultados da busca, notícias e ementas são pistas."""
