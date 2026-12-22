function montar26(inicio) {
  "use strict";
  const host = document.createElement("div");
  document.body.appendChild(host);
  const raiz = host.attachShadow({mode:"open"});
  raiz.innerHTML = `
  <style>
    :host{display:block;color:#16332e;background:#fff;font:14px/1.45 system-ui,sans-serif;min-width:0}
    *{box-sizing:border-box} [hidden]{display:none!important}
    main{border:1px solid #cbded7;border-radius:14px;overflow:hidden;max-width:1120px;margin:6px auto}
    header,.linha,.acoes,.meta{display:flex;flex-wrap:wrap;align-items:center;gap:8px}
    header{padding:12px 16px;background:#113e35;color:#fff;justify-content:space-between}
    header small{color:#c8e5dc;display:block;overflow-wrap:anywhere}
    header strong{font-size:16px} .meta{gap:16px;font-variant-numeric:tabular-nums}
    .meta span{white-space:nowrap} .meta b{font-size:17px}
    .corpo{padding:11px 15px} .linha{justify-content:space-between;margin-bottom:7px}
    #estado{font-weight:650;color:#12604d} #estado.ativo:before{content:"";display:inline-block;vertical-align:-2px;
      width:12px;height:12px;border:2px solid #cee4dc;border-top-color:#0d7159;border-radius:50%;
      animation:girar 1s linear infinite;margin-right:7px}
    @keyframes girar{to{transform:rotate(360deg)}} @media(prefers-reduced-motion:reduce){#estado.ativo:before{animation:none}}
    textarea,input:not([type=checkbox]),select,button{color:inherit;background:#fff;font:inherit;border:1px solid #a6bcb6;
      border-radius:8px;padding:8px 10px;max-width:100%}
    textarea,select,input:not([type=checkbox]){width:100%} textarea{display:block;height:66px;resize:vertical;min-height:52px;max-height:155px}
    button{font-weight:600;cursor:pointer} button:hover{background:#f1f8f5}
    button.principal{background:#116b55;border-color:#116b55;color:white} button.principal:hover{background:#0c513f}
    button:disabled{opacity:.55;cursor:default} :focus-visible{outline:3px solid #3399d7;outline-offset:2px}
    #encerrar{margin-left:auto;color:#883c28} .acoes{margin:8px 0 5px}
    small,#ajuda{font-size:12px;color:#4b635f} #aviso,#erro{font-size:13px;overflow-wrap:anywhere}
    #aviso{color:#19654c} #erro{color:#97391e;font-weight:600}
    details>summary{cursor:pointer;font-weight:600} #lista{max-height:92px;overflow:auto;overflow-wrap:anywhere}
    #pausa,#falha{border:1px solid #e6c57d;background:#fff9eb;padding:11px;border-radius:10px;margin-top:8px}
    #pedido{max-height:120px;overflow:auto;white-space:pre-wrap;overflow-wrap:anywhere;margin:5px 0}
    #pausa label{display:block;margin:6px 0} #pausa button{margin-top:6px}
    .barra{background:#f1f6f4;border-top:1px solid #d8e6e1;padding:8px 15px;display:flex;flex-wrap:wrap;gap:8px;justify-content:space-between}
    #saida{height:285px;overflow:auto;overscroll-behavior:contain;padding:8px 15px;overflow-wrap:anywhere}
    pre{white-space:pre-wrap;overflow-wrap:anywhere;font:13px/1.5 ui-monospace,Consolas,monospace;margin:0;color:#284740}
    #vazio{padding:26px 0;color:#57706b;text-align:center} #modo{font-weight:500;color:#526d67}
    #statuslog{color:#97391e} @media(max-width:530px){.corpo{padding:9px}.meta{gap:10px}button{font-size:13px}#encerrar{margin-left:0}#saida{height:230px}}
    #lotes{max-height:122px;overflow:auto} #lotes progress{accent-color:#116b55;width:100%;height:8px;display:block}
    #lotes>div{padding:5px 0;font-size:13px}
    #sinal{background:#dcf5e6;border-left:4px solid #197452;padding:9px;margin:7px 0;font-weight:650}
    #sinal[data-tipo="pausa"]{background:#fff4d6;border-color:#b16b11;color:#754209}
    #sinal[data-tipo="falha"]{background:#ffe7e1;border-color:#ac3921;color:#812e1d}
    #ajustes{display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:13px}
    #ajustes button{padding:5px 9px}
  </style>
  <main>
    <header><div><strong>Agente Previdenciário</strong><small id="nome"></small></div>
      <div class="meta"><span>Na fila <b id="espera">0</b></span><span>Entregues <b id="entregues">0</b></span></div>
    </header>
    <div class="corpo">
      <div class="linha"><span id="estado" role="status">Abrindo a conversa…</span>
        <details id="fila"><summary>Ver fila</summary><div id="lista"></div></details></div>
      <div id="alertas" hidden>
        <div id="ajustes"><label><input type="checkbox" id="som" checked> Som</label>
        <button id="testar">Testar som</button><button id="sistema">Ativar notificações</button>
        <small id="permissao" role="status">Avisos visuais ativos</small></div>
        <div id="sinal" role="alert" hidden></div>
        <div id="lotes" aria-label="Progresso por lote" aria-live="polite"></div>
      </div>
      <div id="seguranca" hidden role="alert" aria-live="assertive" style="padding:12px 14px;margin:8px 0;border-left:4px solid #9b3b15;background:#fff2e4;color:#542710;white-space:pre-wrap"></div>
      <label for="entrada"><b>Você</b></label>
      <textarea id="entrada" placeholder="Escreva sua pergunta ou cole uma lista, uma pergunta por linha." aria-describedby="ajuda"></textarea>
      <div class="acoes">
        <button class="principal" id="enviar">Enviar</button>
        <button id="lote">Enviar várias perguntas</button>
        <button id="suspender" hidden title="Bloqueia novas delegações nesta abertura. Não cancela uma chamada já enviada.">Suspender delegações</button>
        <button id="encerrar">Encerrar atendimento</button>
      </div>
      <div id="ajuda">Enter envia uma pergunta. Shift + Enter quebra a linha. Para uma lista, use o segundo botão. Cada consulta pode gerar cobrança de API.</div>
      <div id="aviso" role="status"></div><div id="erro" role="alert"></div><div id="statuslog"></div>
      <div id="falha" hidden>Pedidos preservados. Confira a causa antes de continuar. Uma consulta incompleta pode gerar nova cobrança.
        <button id="retomar">Retomar pedido</button></div>
      <div id="pausa" hidden>
        <strong id="motivo"></strong><div id="pedido" tabindex="0"></div>
        <label id="campoEnte">Complemento solicitado<input id="ente" placeholder="Informe o ente ou a opção solicitada"></label>
        <label id="campoDecisao">Decisão humana<select id="decisao">
          <option value="">Selecione para decidir</option><option value="aprovar">Aprovar a proposta</option>
          <option value="rejeitar">Rejeitar a proposta</option><option value="editar">Editar com fonte</option>
        </select></label>
        <div id="edicao" hidden><label>Redação ou pedido de conferência<select id="alternativas"></select></label>
          <label id="campoTexto">Texto da revisão<input id="revisao" placeholder="Solicito verificar a vigência da norma."></label>
          <label id="campoFonte">Fonte<select id="fonte"></select></label></div>
        <button id="responder" class="principal">Responder à pausa</button>
        <small>Para manter a pausa salva, encerre o atendimento.</small>
      </div>
    </div>
    <div class="barra"><strong>Acompanhamento e respostas <span id="modo"></span></strong>
      <label><input id="seguir" type="checkbox" checked> Acompanhar o final</label></div>
    <div id="saida" tabindex="0" aria-label="Histórico desta abertura">
      <div id="vazio">As etapas da pesquisa e as respostas aparecerão aqui.</div>
    </div>
  </main>`;
  const el = id => raiz.getElementById(id);
  const auditoria = inicio.auditoria || (inicio.governanca ? "28G" : "26G");
  if(inicio.governanca) {
    el("suspender").hidden = false;
    el("suspender").onclick=()=>solicitar("suspender");
    el("ajuda").textContent += " Assistente de IA. Suspender bloqueia novas delegações e retém conclusões pendentes até reabrir.";
  }
  const entrada = el("entrada"), saida = el("saida");
  el("nome").textContent = inicio.nome + " · " + inicio.modelo;
  el("modo").textContent = inicio.tecnico ? "· Técnico" : "· Usuário";
  let atual = null, comando = null, resolver = null, timer, trava = false, pausaId = null, ultimoTexto;
  // Avisos locais. Nenhuma pergunta, nome ou decisão é enviada à área de trabalho.
  let audio = null, sistemaAtivo = false, ultimaPausa = "", versaoLista = "";
  const vistos = new Set();
  function nota(t) {el("permissao").textContent=t; tamanho();}
  function habilitarSom(){
    if(!el("som").checked) return;
    try {
      audio ??= new (window.AudioContext || window.webkitAudioContext)();
      if(audio.state==="suspended") audio.resume().catch(()=>nota("Som bloqueado. Clique em Testar som."));
    } catch { nota("Áudio indisponível. Aviso visual ativo."); }
  }
  function tocar(tipo) {
    if(!el("som").checked) return;
    habilitarSom();
    if(!audio) return;
    try {
      const notas = tipo==="ok" ? [523,659,784] : tipo==="pausa" ? [880,660,880] : [392,294,196];
      notas.forEach((hz,i)=>{
        const o=audio.createOscillator(),g=audio.createGain(),t=audio.currentTime+i*0.23;
        o.frequency.value=hz; g.gain.setValueAtTime(0,t);
        g.gain.linearRampToValueAtTime(0.11,t+0.02);g.gain.exponentialRampToValueAtTime(0.001,t+0.21);
        o.connect(g); g.connect(audio.destination);o.start(t);o.stop(t+0.22);
      });
    } catch {nota("Som indisponível. Aviso visual ativo.");}
  }
  function notificar(tipo,texto,id){
    if(vistos.has(id)) return;
    vistos.add(id);
    const card=el("sinal");
    card.hidden=false;card.dataset.tipo=tipo;card.textContent=texto;
    tocar(tipo);
    if(!sistemaAtivo) return;
    try {
      if(Notification.permission!=="granted") throw Error();
      const aviso=new Notification("Agente Previdenciário",{body:texto,tag:"rpps-"+id,silent:true});
      aviso.onclick=()=>{window.focus();aviso.close();};
    } catch {sistemaAtivo=false;el("sistema").textContent="Ativar notificações";nota("Sistema indisponível. Avisos no painel mantidos.");}
  }
  if(inicio.governanca){
    el("alertas").hidden=false;
    el("testar").onclick=()=>{el("som").checked=true;tocar("ok");};
    el("som").onchange=()=>{if(el("som").checked) habilitarSom();};
    el("sistema").onclick=async()=>{
      habilitarSom();
      if(sistemaAtivo){sistemaAtivo=false;el("sistema").textContent="Ativar notificações";nota("Avisos somente no painel");return;}
      try{
        if(!window.isSecureContext || !("Notification" in window)) throw Error();
        const p=Notification.permission==="default" ? await Notification.requestPermission() : Notification.permission;
        if(p!=="granted") throw Error();
        const teste=new Notification("Agente Previdenciário",{body:"Notificações ativadas nesta sessão.",silent:true});
        setTimeout(()=>teste.close(),4500);
        sistemaAtivo=true;el("sistema").textContent="Desativar notificações";nota("Permissão concedida pelo navegador");
      }catch{nota("Notificação do sistema indisponível ou bloqueada neste painel. Som e aviso visual continuam disponíveis.");}
    };
  }
  function progresso(q,abriu){
    const grupos=q.lotes||[], id=q.pausa?.id||"";
    if(ultimaPausa!==id || (el("sinal").dataset.tipo==="falha" && !q.ocorrencia)) el("sinal").hidden=true;
    ultimaPausa=id;
    const versao=JSON.stringify(grupos);
    if(versao!==versaoLista) {
      versaoLista=versao;
      const painel=el("lotes");painel.replaceChildren();
      for(const g of grupos){
        const fim=g.concluidas===g.recebidas, parcial=g.previstas!==g.recebidas;
        const pct=Math.floor(100*g.concluidas/g.previstas);
        const tempo=Math.floor(g.segundos/60)+" min "+(g.segundos%60)+" s";
        const titulo="Lote "+g.numero+(parcial?" · envio incompleto":fim?" concluído":" em andamento");
        const texto=titulo+" · "+g.concluidas+"/"+g.previstas+" ("+pct+"%)"+
          (parcial?" · recebidas "+g.recebidas:"")+" · revisões "+g.revisoes+" · complementos "+(g.pausas-g.revisoes)+
          " · completas na data-base "+(g.datadas||0)+" · parciais "+g.parciais+" · retidas "+g.retidas+(fim?" · "+tempo:"");
        const linha=document.createElement("div"),bar=document.createElement("progress");
        linha.textContent=texto;bar.max=g.previstas;bar.value=g.concluidas;bar.setAttribute("aria-label",titulo);
        linha.append(bar);painel.append(linha);
        if(fim) {
          if(abriu) vistos.add(g.id);
          else notificar(parcial?"falha":"ok",texto,g.id);
        }
      }
      painel.scrollTop=painel.scrollHeight;
    }
    const turno=q.pendentes[0]?.turno;
    if(q.estado==="pausada" && id){
      const compl=["complemento_a2a","escopo_regime_95","complemento_router_35"].includes(q.pedido?.tipo);
      notificar("pausa",(compl?"Complemento necessário":"Intervenção humana necessária")+" · turno "+turno+" · Responder à pausa","pausa-"+id);
    } else if(q.estado==="falha" || q.estado==="recuperar"){
      notificar("falha","Processamento interrompido · turno "+turno+" · Confira a fila","falha-"+q.primeiro+"-"+q.ocorrencia);
    } else if(q.recibo?.erro && q.recibo.restante){
      notificar("falha","Envio incompleto. Confira a fila e as perguntas restantes.","envio-"+q.ticket);
    }
  }

  function tamanho() {
    if (window.google?.colab?.output?.setIframeHeight)
      window.google.colab.output.setIframeHeight(document.documentElement.scrollHeight, true);
  }
  function incluir(tipo, valor) {
    el("vazio").hidden = true;
    if(tipo === "cartao") {
      // Somente os cartões HTML escapados da rotina de apresentação do agente.
      const div = document.createElement("div");
      div.innerHTML = valor;
      saida.append(div);
      ultimoTexto = null;
    } else {
      if(!ultimoTexto) { ultimoTexto = document.createElement("pre"); saida.append(ultimoTexto); }
      ultimoTexto.append(document.createTextNode(valor));
    }
  }
  for(const item of inicio.historico) {
    incluir("texto", "Histórico · turno " + item.turno + " · " + item.pergunta);
    incluir("cartao", item.cartao);
  }
  function seguir() { if(el("seguir").checked) saida.scrollTop = saida.scrollHeight; }
  el("seguir").onchange = seguir;
  el("fila").ontoggle = tamanho;
  function liberar() {
    if (!resolver) return;
    clearTimeout(timer);
    const r = resolver; resolver = null;
    const valor = comando; comando = null;
    r(valor);
  }
  function controles() {
    const bloqueio = !atual || atual.encerrando || trava;
    for (const b of raiz.querySelectorAll("button")) b.disabled = bloqueio;
    entrada.disabled = !atual || atual.encerrando;
  }
  function solicitar(acao) {
    if(!atual || trava || atual.encerrando) return;
    const texto = entrada.value;
    if (["lote","enviar"].includes(acao) && !texto.trim()) {
      el("erro").textContent = "Escreva uma pergunta antes de enviar."; entrada.focus(); return;
    }
    if (acao==="responder" && !el("campoDecisao").hidden && !el("decisao").value) {
      el("erro").textContent = "Selecione uma decisão antes de responder."; return;
    }
    if (acao==="encerrar" && texto.trim() && !window.confirm("Há texto ainda não enviado. Encerrar sem enviá-lo?")) return;
    if (inicio.governanca) habilitarSom();
    comando = {acao, ticket:atual.ticket, primeiro:atual.primeiro, pausa_id:pausaId};
    if(acao==="lote" || acao==="enviar") {
      comando.texto = texto; entrada.readOnly = true;
    } else if(acao==="responder") {
      Object.assign(comando,{ente:el("ente").value.trim(), escolha:el("decisao").value,
        redacao:el("alternativas").value || el("revisao").value.trim(), fonte:el("fonte").value});
    }
    el("aviso").textContent = acao==="encerrar" ? "Encerrando a entrada…" : "Confirmando recebimento…";
    el("erro").textContent = "";
    trava = true; controles(); liberar();
  }
  ["enviar","lote","encerrar","responder","retomar"].forEach(k=>el(k).onclick=()=>solicitar(k));
  entrada.onkeydown=e=>{
    if(e.key==="Enter" && !e.shiftKey && !e.isComposing) {
      e.preventDefault(); if(!e.repeat) solicitar("enviar");
    }
  };
  function editar() {
    el("edicao").hidden = el("decisao").value!=="editar";
    el("campoTexto").hidden = !!el("alternativas").value;
    tamanho();
  }
  el("decisao").onchange = el("alternativas").onchange = editar;
  function exibirPausa(p,id) {
    if(pausaId===id) return;
    pausaId=id;
    el("pausa").hidden = !p;
    if(!p) return;
    const ente=["complemento_a2a","escopo_regime_95","complemento_router_35"].includes(p.tipo);
    el("ente").placeholder=p.tipo==="complemento_router_35" ? "Município/UF" : "Informe o ente ou a opção solicitada";
    el("campoDecisao").hidden=ente; el("campoEnte").hidden=!ente;
    el("motivo").textContent = ente ? "Complete a informação deste turno" : "Revise a proposta antes de liberar";
    el("pedido").textContent = ente ? p.pergunta : (p.tipo==="autorizacao_25" ?
      [p.pergunta,p.motivo,...p.evidencias,...p.fontes.map((f,i)=> "Fonte "+(i+1)+" · "+f),
        "Proposta · "+p.proposta, p.limite].join("\n") : JSON.stringify(p,null,2));
    el("decisao").value=el("revisao").value=el("ente").value="";
    el("alternativas").replaceChildren(new Option("Escrever a revisão",""));
    for (const alt of p.alternativas||[]) el("alternativas").add(new Option(alt,alt));
    el("fonte").replaceChildren(new Option("Selecione o documento",""));
    for (const [i,f] of (p.fontes||[]).entries()) el("fonte").add(new Option((i+1)+" · "+f,String(i+1)));
    el("campoFonte").hidden = p.tipo!=="autorizacao_25";
    el("decisao").querySelector('[value=editar]').disabled = p.tipo==="autorizacao_25" && !p.fontes.length;
    editar();
  }
  controles();
  return function atualizar(q) {
    const abriu = !atual;
    atual = q;
    if (inicio.governanca && q.orientacoes?.length) {
      const texto = q.orientacoes.join("\n\n") + "\nNenhum serviço externo foi acionado pelo assistente.";
      const alerta = el("seguranca");
      if (alerta.textContent !== texto) { alerta.textContent = texto; alerta.hidden = false; }
    }
    if(q.recibo) {
      const r=q.recibo;
      if(r.aceitas) entrada.value = r.erro ? (r.restante ?? entrada.value.split(/\r?\n/).filter(x=>x.trim()).slice(r.aceitas).join("\n")) : "";
      el("aviso").textContent = r.aviso;
      el("erro").textContent = r.erro;
      trava=false; entrada.readOnly=false;
    }
    controles();
    if(abriu || q.recibo?.aceitas) entrada.focus({preventScroll:true});
    const ativo=q.estado==="executando", turno=q.pendentes[0]?.turno;
    const nomes={livre:"Pronto para receber perguntas",executando:"Pesquisa em andamento · turno "+turno,
       pausada:"Aguardando sua resposta · turno "+turno,falha:"Falha no turno "+turno,recuperar:"Retomada necessária · turno "+turno};
    el("estado").classList.toggle("ativo",ativo);
    el("estado").textContent = q.fim ? "Atendimento encerrado · "+q.total+" por concluir" :
      (q.encerrando ? "Entrada fechada · " : "") + nomes[q.estado];
    el("espera").textContent=q.espera;
    el("entregues").textContent=q.entregues;
    el("lista").textContent=q.total ? "" : "Fila vazia";
    q.pendentes.forEach((p,i)=>{
      const item=document.createElement("div");
      item.textContent=(i===0 && ativo ? "Em curso" : "Pendente")+" · "+p.turno+" · "+p.texto;
      el("lista").append(item);
    });
    if(q.erro_log) el("statuslog").textContent="Falha no TXT da sessão. Confira o histórico e a fila na "+auditoria+".";
    el("falha").hidden=q.fim || !["falha","recuperar"].includes(q.estado);
    exibirPausa(q.fim ? null : q.pedido,q.fim ? null : q.pausa?.id||null);
    for(const [tipo,valor] of q.eventos) incluir(tipo,valor);
    if (inicio.governanca) progresso(q,abriu);
    if(q.fim) el("aviso").textContent = q.total ? "Fila salva. Reabra o mesmo nome e provedor para continuar." : "Confira as entregas na "+auditoria+".";
    if((abriu || q.eventos.length) && el("seguir").checked) seguir();
    tamanho();
    if(q.fim) return null;
    return new Promise(resolve=>{
      resolver=resolve;
      if(comando) liberar();
      else timer=setTimeout(liberar,ativo ? 550 : 7000);
    });
  };
}
