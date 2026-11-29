(() => {
  'use strict';
  const audio=document.querySelector('#audio');
  if(!audio)return;
  const play=document.querySelector('#play'), wave=document.querySelector('#waveform'), volume=document.querySelector('#volume'), status=document.querySelector('#audio-status');
  let lang=document.documentElement.lang.startsWith('zh')?'zh':'en';
  let state='ready', attempted=false;
  const messages={ready:['Press play to listen.','点击播放按钮试听。'],playing:['Playing the signature lead fill.','正在试听标志音色。'],paused:['Paused.','已暂停。'],ended:['Excerpt finished. Replay anytime.','试听结束，可随时重播。'],error:['Audio could not be loaded. Press play to retry.','音频加载失败，点击播放重试。'],loading:['Loading audio…','正在加载音频…']};
  const time=v=>`${Math.floor((v||0)/60)}:${String(Math.floor((v||0)%60)).padStart(2,'0')}`;
  function update(){
    const ratio=audio.duration?audio.currentTime/audio.duration:0;
    document.querySelector('#progress-rect').setAttribute('width',String(900*ratio));
    wave.setAttribute('aria-valuenow',String(Math.round(ratio*100)));
    wave.setAttribute('aria-valuetext',`${time(audio.currentTime)} / ${time(audio.duration)}`);
    document.querySelector('#audio-time').textContent=time(audio.currentTime);
    if(Number.isFinite(audio.duration))document.querySelector('#audio-duration').textContent=time(audio.duration);
    play.textContent=audio.paused?'▶':'Ⅱ';
    play.setAttribute('aria-label',lang==='zh'?(audio.paused?'播放音频':'暂停音频'):(audio.paused?'Play audio':'Pause audio'));
    status.textContent=messages[state][lang==='zh'?1:0];
  }
  audio.volume=.18;audio.loop=false;
  // A small local Blob also supports seeking on static servers without byte ranges.
  const prepared=fetch(audio.getAttribute('src')).then(response=>{
    if(!response.ok)throw new Error('Audio request failed');
    return response.blob();
  }).then(blob=>{audio.src=URL.createObjectURL(blob);audio.load();}).catch(()=>{});
  play.addEventListener('click',async()=>{
    if(!audio.paused){audio.pause();return;}
    if(audio.error)audio.load();
    if(audio.ended)audio.currentTime=0;
    state='loading';update();
    try{await prepared;await audio.play();}catch{state='error';update();}
  });
  volume.addEventListener('input',()=>{audio.volume=Number(volume.value)/100;document.querySelector('#volume-value').textContent=volume.value+'%';});
  wave.addEventListener('click',e=>{const r=wave.getBoundingClientRect();if(Number.isFinite(audio.duration))audio.currentTime=Math.max(0,Math.min(1,(e.clientX-r.left)/r.width))*audio.duration;});
  wave.addEventListener('keydown',e=>{if(!['ArrowLeft','ArrowRight','Home','End'].includes(e.key)||!Number.isFinite(audio.duration))return;e.preventDefault();audio.currentTime=e.key==='Home'?0:e.key==='End'?audio.duration:Math.max(0,Math.min(audio.duration,audio.currentTime+(e.key==='ArrowLeft'?-.25:.25)));});
  ['timeupdate','loadedmetadata','seeked'].forEach(type=>audio.addEventListener(type,update));
  audio.addEventListener('play',()=>{state='playing';update();});
  audio.addEventListener('pause',()=>{if(audio.error)state='error';else if(!['ended','error'].includes(state))state='paused';update();});
  audio.addEventListener('ended',()=>{state='ended';update();});
  audio.addEventListener('error',()=>{state='error';update();});
  document.addEventListener('languagechange',e=>{lang=e.detail;update();});
  async function entryPlay(){if(attempted||document.hidden)return;attempted=true;try{await prepared;await audio.play();}catch{state=audio.error?'error':'ready';update();}}
  window.addEventListener('pageshow',entryPlay);
  document.addEventListener('visibilitychange',()=>{if(!attempted)entryPlay();});
  window.addEventListener('pagehide',()=>{audio.pause();audio.currentTime=0;});
  document.querySelectorAll('[data-filter]').forEach(button=>button.addEventListener('click',()=>{
    document.querySelectorAll('[data-filter]').forEach(b=>b.setAttribute('aria-pressed',String(b===button)));
    document.querySelectorAll('.release').forEach(item=>{item.hidden=button.dataset.filter!=='all'&&item.dataset.label!==button.dataset.filter;});
  }));
  update();
})();
