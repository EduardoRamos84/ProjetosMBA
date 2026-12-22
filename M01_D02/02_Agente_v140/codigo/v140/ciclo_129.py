"""Aula 8 · Um ciclo de eventos por processo para as chamadas assíncronas vigiadas."""
import asyncio
import atexit
import os
from concurrent.futures import TimeoutError as EsperaEsgotada
from threading import Event, Lock, Thread, current_thread
from time import monotonic

class CicloDoServico:
    """O transporte HTTP pode compartilhar conexões. O contexto de cada tarefa é próprio."""
    def __init__(self):
        self.trava=Lock()
        self.thread=None
        self.loop=None
        self.pid=os.getpid()
        self.encerrado=False

    def _manter(self,pronto):
        loop=asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        self.loop=loop
        loop.call_soon(pronto.set)
        try:
            loop.run_forever()
        finally:
            pendentes=asyncio.all_tasks(loop)
            for t in pendentes:t.cancel()
            if pendentes:
                loop.run_until_complete(asyncio.gather(*pendentes,return_exceptions=True))
            loop.run_until_complete(loop.shutdown_asyncgens())
            asyncio.set_event_loop(None)
            loop.close()

    def _obter(self):
        if self.pid!=os.getpid():raise RuntimeError("Ciclo de outro processo.")
        if self.encerrado:raise RuntimeError("Serviço assíncrono encerrado.")
        if self.thread is None:
            pronto=Event()
            self.thread=Thread(target=self._manter,args=(pronto,),name="rpps-ciclo-servico",daemon=True)
            self.thread.start()
            if not pronto.wait(3):raise RuntimeError("Ciclo de eventos indisponível.")
        if not self.loop or not self.loop.is_running() or not self.thread.is_alive():
            raise RuntimeError("Ciclo de eventos indisponível.")
        if current_thread() is self.thread:raise RuntimeError("Espera circular no ciclo de eventos.")
        return self.loop

    def executar(self,fabrica,segundos,evento):
        """Mantém o contexto do solicitante e limita somente a espera desta operação."""
        fim=monotonic()+segundos
        if segundos<=0:raise TimeoutError()
        async def iniciar():
            restante=fim-monotonic()
            if restante<=0:raise TimeoutError()
            return await fabrica(restante)
        with self.trava:
            loop=self._obter()
            tarefa=iniciar()
            try:
                futuro=asyncio.run_coroutine_threadsafe(tarefa,loop)
            except BaseException:
                tarefa.close()
                raise
        try:
            # O temporizador interno encerra a tarefa. A pequena tolerância só recolhe o cancelamento.
            return futuro.result(timeout=max(0,fim-monotonic())+.10)
        except EsperaEsgotada:
            if not futuro.done():
                evento["descartar_retorno_tardio"]=True
                futuro.cancel()
            raise

    def fechar(self):
        """Encerramento idempotente no fim do processo, nunca no fim de uma chamada."""
        if self.pid!=os.getpid():return
        with self.trava:
            if self.encerrado:return
            self.encerrado=True
            if self.loop and self.loop.is_running():self.loop.call_soon_threadsafe(self.loop.stop)
        if self.thread and self.thread is not current_thread():self.thread.join(timeout=2)

SERVICO=CicloDoServico()

def executar(fabrica,segundos,evento):
    return SERVICO.executar(fabrica,segundos,evento)

def _novo_processo():
    global SERVICO
    SERVICO=CicloDoServico()

if hasattr(os,"register_at_fork"):os.register_at_fork(after_in_child=_novo_processo)
atexit.register(lambda:SERVICO.fechar())
