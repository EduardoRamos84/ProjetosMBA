// Node.js. Exercita as funções reais do painel com periféricos simulados.
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path");
const codigo=fs.readFileSync(path.join(__dirname,"../painel_26.js"),"utf8");
const trecho=codigo.slice(codigo.indexOf("// Avisos locais."),codigo.indexOf("function tamanho()"));
function iniciar(permissao){
  const campos={},sons=[],avisos=[];
  const novo=()=>({dataset:{},hidden:true,checked:true,replaceChildren(){},append(){},setAttribute(){}});
  const el=k=>campos[k]??=novo();
  class Notification {
    static permission=permissao;
    constructor(t,op){avisos.push(op.body)}
    close(){}
  }
  class AudioContext{
    createOscillator(){const frequency={};return {frequency,connect(){},start(){sons.push(frequency.value)},stop(){}}}
    createGain(){return {gain:{setValueAtTime(){},linearRampToValueAtTime(){},exponentialRampToValueAtTime(){}},connect(){}}}
  }
  const window={AudioContext,Notification,isSecureContext:true};
  const progresso=Function("window","Notification","el","inicio","document","tamanho","setTimeout",
       '"use strict";\n'+trecho+'\nreturn progresso;')(window,Notification,el,{governanca:true},{createElement:novo},()=>{},()=>{});
  return {el,sons,avisos,progresso};
}
(async()=>{
 const grupo={id:"a",numero:1,previstas:2,recebidas:2,concluidas:2,segundos:61,pausas:0,revisoes:0,datadas:1,parciais:1,retidas:0};
 const q={estado:"livre",pendentes:[],lotes:[grupo]};
 for(const p of ["granted","denied"]){
    const {el,sons,avisos,progresso}=iniciar(p);
    await el("sistema").onclick();
    progresso(q,true);
    assert.equal(sons.length,0);
    const pausa={estado:"pausada",pausa:{id:"p1"},pendentes:[{turno:3,texto:"confidencial"}],
      pedido:{tipo:"autorizacao_25"},lotes:[grupo,{...grupo,id:"b",numero:2,concluidas:0}]};
    progresso(pausa,false);progresso(pausa,false);
    assert.match(el("sinal").textContent,/Intervenção humana/);
    assert.deepEqual(sons,[880,660,880]);
    const fim={...q,lotes:[grupo,{...grupo,id:"b",numero:2}]};
    progresso(fim,false);progresso(fim,false);
    assert.match(el("sinal").textContent,/Lote 2 concluído · 2\/2/);
    assert.match(el("sinal").textContent,/completas na data-base 1/);
    assert.deepEqual(sons.slice(3),[523,659,784]);
    el("som").checked=false;
    progresso({...pausa,lotes:fim.lotes,pausa:{id:"p2"},pedido:{tipo:"complemento_a2a"}},false);
    assert.match(el("sinal").textContent,/Complemento necessário/);
    progresso({...pausa,lotes:fim.lotes,estado:"falha",pausa:null,ocorrencia:12},false);
    assert.match(el("sinal").textContent,/interrompido/);
    assert.equal(sons.length,6);
    assert.equal(avisos.length,p==="granted"?5:0);
    assert(!avisos.join("").includes("confidencial"));
 }
 console.log("OK · avisos, som, silêncio, permissão, privacidade e deduplicação em simulação");
})().catch(e=>{console.error(e);process.exitCode=1});
