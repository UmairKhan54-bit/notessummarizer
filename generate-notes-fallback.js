(function(){
function ready(fn){if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',fn);else fn()}
ready(function(){
 const btn=document.getElementById('summarizeBtn');
 if(!btn||btn.dataset.reliableHandler==='1')return;
 btn.dataset.reliableHandler='1';
 btn.addEventListener('click',function(ev){
  ev.preventDefault();ev.stopImmediatePropagation();
  const input=document.getElementById('sourceText'),status=document.getElementById('inputStatus'),result=document.getElementById('result'),resultStatus=document.getElementById('resultStatus'),exportTools=document.getElementById('exportTools');
  const text=(input&&input.value||'').replace(/\r/g,'\n').replace(/[ \t]+/g,' ').replace(/\n{3,}/g,'\n\n').trim();
  const count=(text.match(/[\p{L}\p{N}]+/gu)||[]).length;
  status.textContent='';resultStatus.textContent='';
  if(count<15){status.textContent='Paste or upload at least 15 words before generating notes.';if(input)input.focus();return}
  btn.disabled=true;btn.textContent='Generating notes…';
  try{
   let summary;
   try{
    if(typeof analyze==='function')summary=analyze(text,document.getElementById('lengthSelect').value,document.getElementById('styleSelect').value);
   }catch(err){console.warn('Primary summarizer failed; using backup summarizer.',err)}
   if(!summary){
    let sentences=(text.match(/[^.!?\n]+[.!?]+|[^.!?\n]+$/g)||[]).map(s=>s.trim()).filter(s=>s.length>20);
    if(sentences.length<2)sentences=text.split(/\n+/).map(s=>s.trim()).filter(s=>s.length>20);
    if(sentences.length<2){const w=text.split(/\s+/);sentences=[];for(let i=0;i<w.length;i+=35)sentences.push(w.slice(i,i+35).join(' '))}
    const freq={};(text.toLowerCase().match(/[a-z][a-z'-]{2,}/g)||[]).forEach(w=>freq[w]=(freq[w]||0)+1);
    const stop=new Set('the a an and or but if then than to of in on at for from by with as is are was were be been it this that these their they them not can could should would will may into about over after before also more most some each which who what when where how'.split(' '));
    const ranked=sentences.map((s,i)=>({s,i,score:(s.toLowerCase().match(/[a-z][a-z'-]{2,}/g)||[]).reduce((n,w)=>n+(!stop.has(w)?(freq[w]||0):0),0)/Math.sqrt(Math.max(1,s.length))}));
    const len=document.getElementById('lengthSelect').value,ratio=len==='short'?.15:len==='long'?.4:.25,n=Math.max(1,Math.ceil(ranked.length*ratio));
    const chosen=ranked.sort((a,b)=>b.score-a.score).slice(0,n).sort((a,b)=>a.i-b.i).map(x=>x.s);
    summary={sentences:chosen,points:chosen.slice(0,6),terms:Object.entries(freq).filter(x=>!stop.has(x[0])).sort((a,b)=>b[1]-a[1]).slice(0,12).map(x=>x[0]),wordCount:count,sentenceCount:sentences.length,coverage:Math.round(chosen.length/Math.max(1,sentences.length)*100),length:len,style:document.getElementById('styleSelect').value};
   }
   try{currentText=text;currentSummary=summary;document.getElementById('sourcePreview').textContent=text.slice(0,5000);document.getElementById('sourceMeta').textContent=count+' words';updateStats()}catch(e){}
   if(typeof renderSummary==='function')result.innerHTML=renderSummary(summary);
   else{
    const safe=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
    result.innerHTML='<div class="summary"><h3>Key summary</h3><ul>'+summary.sentences.map(s=>'<li>'+safe(s)+'</li>').join('')+'</ul><h3>Key terms</h3><p>'+summary.terms.map(s=>safe(s)).join(' · ')+'</p></div>';
   }
   exportTools.style.display='flex';resultStatus.textContent='Study notes generated successfully.';status.textContent='Generation complete.';
  }catch(err){console.error(err);status.textContent='Could not generate notes: '+(err.message||'Please try again.');resultStatus.textContent='Generation failed.'}
  finally{btn.disabled=false;btn.textContent='✦ Generate study notes'}
 },true);
});
})();