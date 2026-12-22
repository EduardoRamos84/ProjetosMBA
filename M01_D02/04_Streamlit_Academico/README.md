# Streamlit acadêmico · v140 R4

[Baixar Agente_RPPS_Streamlit_v140_R4.zip completo no Drive](https://drive.google.com/file/d/1OVoc7EBU1C0RV4_-3n3b2zoNyFekGbdH/view?usp=drivesdk) com o acesso já concedido à pasta do projeto.

## Como recuperar o ZIP pelo GitHub

O limite de envio do conector exigiu dividir o arquivo original em duas partes. Elas contêm a R4 completa e podem ser reunidas sem acesso ao Drive.

1. Salve [Agente_RPPS_Streamlit_v140_R4.zip.001](./Agente_RPPS_Streamlit_v140_R4.zip.001), [Agente_RPPS_Streamlit_v140_R4.zip.002](./Agente_RPPS_Streamlit_v140_R4.zip.002) e [REUNIR_ZIP.bat](./REUNIR_ZIP.bat) na mesma pasta. No GitHub, use **Download raw file** em cada arquivo. Se baixou o repositório inteiro, extraia-o primeiro.
2. No Windows, dê dois cliques em `REUNIR_ZIP.bat`. O script reúne as partes e confere o SHA-256 antes de liberar o ZIP. Se o ZIP já existir, ele apenas confere o arquivo.
3. Extraia `Agente_RPPS_Streamlit_v140_R4.zip` em uma pasta nova. Abra `Agente_RPPS/LEIA_ME.txt` e siga as instruções para executar `INICIAR_STREAMLIT.bat`.

O pacote contém o modelo `.env.exemplo`. A consulta local funciona sem chaves. Para usar o modo **Agente v140 · APIs**, configure seu próprio `.env` ao lado de `streamlit_app.py`. As chamadas externas podem gerar custos. Mantenha suas chaves fora do repositório.

## Integridade do ZIP original

- Tamanho de 16.924.490 bytes
- SHA-256 `b6f7cc1bdd32f23dab908c093564eba69911460e8263bc1cc97ab945720b146f`
