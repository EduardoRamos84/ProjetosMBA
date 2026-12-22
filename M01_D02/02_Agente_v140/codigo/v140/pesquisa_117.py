"""Controle por consulta de autoridade. Sem listas de titulares ou respostas."""
from urllib.parse import urlsplit,urldefrag

def dominio(url):
    return (urlsplit(url).hostname or "").lower().removeprefix("www.")

class Visitas:
    """Evita repetir recusas explícitas. Uma consulta posterior começa com um conjunto vazio."""
    def __init__(self):
        self.bloqueados=set()
        self.lidas=set()
    def permitir(self,url):
        chave=urldefrag(url)[0].rstrip("/")
        if dominio(url) in self.bloqueados or chave in self.lidas:
            return False
        self.lidas.add(chave)
        return True
    def registrar(self,url,erro):
        resposta=getattr(erro,"response",None)
        if getattr(resposta,"status_code",None) in (401,403,429):
            self.bloqueados.add(dominio(url))
            return True
        return False

