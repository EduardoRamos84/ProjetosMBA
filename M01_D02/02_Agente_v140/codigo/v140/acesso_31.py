"""Autenticação local por sessão. O segredo é criado na inicialização do processo."""
from collections import deque
from secrets import compare_digest
from time import monotonic
import os
from langgraph_sdk import Auth
from starlette.exceptions import HTTPException

auth = Auth()
chamadas = deque()

@auth.authenticate
async def autenticar(authorization: str | None):
    chave = os.environ.get("PREV_SESSAO", "")
    if len(chave)<32 or not compare_digest((authorization or "").encode(), ("Bearer "+chave).encode()):
        raise Auth.exceptions.HTTPException(status_code=401, detail="Sessão não autorizada.")
    agora = monotonic()
    while chamadas and chamadas[0] < agora-60:
        chamadas.popleft()
    if len(chamadas)>=120:
        raise HTTPException(status_code=429,detail="Limite de requisições por minuto atingido.")
    chamadas.append(agora)
    return {"identity":"operador-da-sessao","is_authenticated":True}
