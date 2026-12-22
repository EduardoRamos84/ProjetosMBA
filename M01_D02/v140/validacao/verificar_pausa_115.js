// Carrega o código real do painel e simula somente os elementos de tela.
const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path');
const src=fs.readFileSync(path.join(__dirname,'../painel_26.js'),'utf8');
const elts={},el=id=>elts[id]??={hidden:true,replaceChildren(){},add(){},querySelector(){return {}}};
const trecho=src.slice(src.indexOf('function exibirPausa('),src.indexOf('  controles();\n  return function atualizar'));
const exibir=Function("el","Option","editar","let pausaId=null;\n"+trecho+"\nreturn exibirPausa")(el,class {},()=>{});
const pedido={tipo:"complemento_router_35",pergunta:"Qual é o município e a UF?"};
exibir(pedido,"p01");
assert.equal(el("pausa").hidden,false);
assert.equal(el("campoEnte").hidden,false);
assert.equal(el("campoDecisao").hidden,true);
assert.equal(el("ente").placeholder,"Município/UF");
assert.equal(el("pedido").textContent,pedido.pergunta);
el("ente").value="Cidade Nova/SP";
exibir(pedido,"p01");
assert.equal(el("ente").value,"Cidade Nova/SP");
exibir(null,null);
assert.equal(el("pausa").hidden,true);
console.log("Pausa do Router · campo visível, texto preservado durante a espera, fechamento correto.");
