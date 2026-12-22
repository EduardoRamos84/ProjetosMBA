"""Alertas locais opcionais. Nenhum texto de conversa entra em JavaScript."""
from uuid import uuid4
import streamlit as st

SOM="""function tocar(){
  try{
    const Audio=window.AudioContext||window.webkitAudioContext;
    const a=window.rppsAudio||(window.rppsAudio=new Audio());
    a.resume();
    const o=a.createOscillator(), g=a.createGain();
    o.type='sine';o.frequency.value=660;
    g.gain.setValueAtTime(.0001,a.currentTime);
    g.gain.exponentialRampToValueAtTime(.075,a.currentTime+.035);
    g.gain.exponentialRampToValueAtTime(.0001,a.currentTime+.38);
    o.connect(g);g.connect(a.destination);o.start();o.stop(a.currentTime+.42);
    return true;
  }catch(e){return false}
}"""


def opcoes():
    st.caption('Apenas nesta aba. Nenhum texto da conversa aparece nas notificações.')
    st.html("""<div id="alertas-rpps"><style>#alertas-rpps button{font:inherit;font-size:.85rem;padding:.4rem .6rem;text-align:left;color:#124657;background:#e4f6f2;border:0;border-radius:.6rem;cursor:pointer;margin:.2rem .3rem .2rem 0} #alertas-rpps small{display:block;color:#57717d}</style>
        <button id="toque-rpps">Ativar som</button><button id="notifica-rpps">Ativar notificações</button><small id="legenda-rpps"></small></div>
        <script>(()=>{"""+SOM+"""
        const b=document.getElementById('toque-rpps'),n=document.getElementById('notifica-rpps'),s=document.getElementById('legenda-rpps');
        function atualizar(){b.textContent=window.somRPPS?'Desativar som':'Ativar e testar som';
        n.textContent=window.avisoRPPS?'Desativar notificações':'Ativar notificações'}
        if(!b||!n)return;atualizar();
        b.onclick=()=>{window.somRPPS=(!window.somRPPS)&&tocar();atualizar()};
        n.onclick=async()=>{try{
             if(window.avisoRPPS){window.avisoRPPS=false;s.textContent='';atualizar();return}
             if(!('Notification' in window)||await Notification.requestPermission()!=='granted')throw Error();
             window.avisoRPPS=true;atualizar()
          }catch(e){s.textContent='Seu navegador não liberou as notificações. Acompanhe pelo painel.'}};
        })()</script>""",unsafe_allow_javascript=True)


def avisar():
    st.html('<script>(()=>{'+SOM+'''
        if(window.somRPPS)tocar();
        if(window.avisoRPPS){try{new Notification('Agente RPPS',{body:'Há uma atualização no atendimento.',silent:true})}catch(e){}}
    })()</script><!--'''+uuid4().hex+'-->',unsafe_allow_javascript=True)
