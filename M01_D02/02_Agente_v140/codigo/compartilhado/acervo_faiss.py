"""Localiza um acervo existente. Não copia nem reconstrói índices."""
from pathlib import Path
import os


def localizar_acervo(raiz, config):
    explicito = os.getenv("FAISS_NACIONAL_PASTA", "").strip()
    if explicito:
        return Path(explicito).expanduser()
    drive = str(config.get("pasta_no_meu_drive") or "").strip()
    if drive:
        return Path("/content/drive/MyDrive") / drive
    return Path(raiz) / (config.get("pasta_relativa") or "dados/faiss_nacional")
