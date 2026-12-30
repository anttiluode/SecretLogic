'use strict';
const el=id=>document.getElementById(id);
const groups=Object.keys(O.by), modes=Object.keys(O.labels);
const questions=groups.flatMap(f=>O.groups[f].flatMap(([a,b])=>[[a,b,f],[b,a,f]]));
const answer=Object.fromEntries(questions.map(([a,b])=>[a,b]));
let view=0,source='light',category='all',filter='all',picture=0,comparison='residual';
const table=(heads,rows)=>'<div class="scroll"><table><thead><tr>'+heads.map(h=>'<th>'+h+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
const val=(s,y)=>'<span class="'+(s===y?'good':'bad')+'">'+s+'</span>';
function buttons(names,active,id,action){
 el(id).innerHTML=names.map((n,i)=>'<button class="'+(i===active?'on':'')+'">'+n+'</button>').join('');
 [...el(id).children].forEach((b,i)=>b.onclick=()=>action(i));
}
const bar=(label,n,color)=>'<div class="line"><span>'+label+'</span><div class="bar" style="width:'+n/138*100+'%;background:'+color+'"></div><code>'+n+'</code></div>';
function overview(){
 el('lab').innerHTML='<h1>What does the signal carry?</h1><p>Eight examples, one fixed intervention. Give Qwen a word and an arrow. Can it retrieve the opposite without seeing the examples again?</p><div class="duo"><article class="panel"><div class="title">Exact answers out of 138</div>'+['examples','signal','shift7','direct','residual','bare','nearestOffset','mirror','negate'].map(k=>bar(O.labels[k]||'Wrong pairs · 7',k==='shift7'?O.audit.shift7.hits:O.overall[k].hits,k==='shift7'?'#ffbf90':k==='signal'?'#93e5c7':'#587f78')).join('')+'</article><article class="panel"><small>THE OVERNIGHT CHECK</small><div class="score">110 = 110</div><p>The real examples beat simple arithmetic. One list with all eight answers in the wrong places tied their score. They solved <b>107 of the same questions</b>.</p><p>That leaves a real ambiguity. Does the signal specify opposition, or does it help Qwen produce a familiar contrast?</p><button onclick="go(1)">Inspect the wrong pairs →</button></article></div><h2>Which families transferred?</h2><p>The signal beat the strongest overall arithmetic method in 8 of 10 families. Every row below counts first-place matches. Click a family to examine its words.</p>'+table(['Family','Queries','Signal','Arithmetic','Wrong pairs · 7','Bare','Live'],groups.map(f=>{let r=O.by[f];return ['<button onclick="family(\''+f+'\')">'+f+'</button>',r.signal.n,r.signal.hits,r.residual.hits,questions.filter(([x,y,g])=>f===g&&O.audit.shift7.predictions[x]===y).length,r.bare.hits,r.examples.hits]}))+'<h2>Scoring details</h2><p>First removes the query and considers 23,789 vocabulary entries. Raw first keeps every token. Two-way pairs require both directions to win. MRR averages reciprocal ranks.</p>'+table(['Method','First','Raw first','Top five','Pairs / 69','MRR'],modes.map(k=>{const r=O.overall[k];return [O.labels[k],r.hits,r.raw??'—',r.five,r.cycles,r.mrr.toFixed(3)]}))+'<p class="mini">The two-vector signal adds the average change from eight demonstrations to the last two positions after block 19. Block and gain were selected on six validation pairs. The eight donor pairs and all validation words were excluded from the test. Pretraining could contain every answer.</p>';
}
function shifts(){
 el('lab').innerHTML='<h1>Break the pairings</h1><p>Keep the source words and slide every answer down the list, wrapping around at the end. The answer vocabulary stays the same. A separate signal is measured for each list.</p><div class="duo"><article class="panel"><div class="row"><small>ANSWER SHIFT</small><span class="score" id="shiftNum"></span></div><input aria-label="Shift answers" style="width:100%;accent-color:#94e5ca" type="range" min="0" max="7" value="7" oninput="shift(+this.value)"><div id="pairs"></div></article><article class="panel" id="shiftResults"></article></div><h2>Where the tie breaks</h2><p>Six queries change from correct to wrong or vice versa between the true pairing and shift 7. Green marks the specified answer.</p>'+table(['Input','Key','True pairs','Shift 7'],questions.filter(([x,y])=>(O.audit.live.predictions[x]===y)!==(O.audit.shift7.predictions[x]===y)).map(([x,y])=>[x,y,val(O.audit.live.predictions[x],y),val(O.audit.shift7.predictions[x],y)]))+'<h2>Additional controls</h2>'+table(['Control','First','Raw first','Top five','MRR'],Object.keys(O.audit).map(k=>{let a=O.audit[k];return [k.replaceAll('_',' '),a.hits,a.raw,a.top5,a.mrr.toFixed(3)]}))+'<p>Wrong pairings range from 56 to 110. Unrelated nouns get 84. Copying gets 37 after filtering and zero raw. These conditions do not isolate a precise contribution from formatting.</p>';
 shift(7);
}
function shift(i){
 const t=O.groups.train;
 el('shiftNum').textContent=i;
 el('pairs').innerHTML=table(['Word','Demonstrated answer'],t.map(([x,y],j)=>[x,val(t[(j+i)%8][1],y)]));
 const a=O.audit[i?'shift'+i:'live'];
 el('shiftResults').innerHTML='<small>FIRST PLACE</small><div class="score">'+a.hits+' / 138</div>'+Array.from({length:8},(_,j)=>bar(j?'Shift '+j:'True pairs',O.audit[j?'shift'+j:'live'].hits,j===i?'#ffbf90':'#639c8c')).join('')+'<p class="mini">Raw first '+a.raw+' · top five '+a.top5+' · MRR '+a.mrr.toFixed(3)+'</p>';
}
function family(f){category=f;filter='all';source=O.groups[f][0][0];go(2)}
function choices(list,active){return list.map(x=>'<option '+(x===active?'selected':'')+'>'+x+'</option>').join('')}
function explore(){
 el('lab').innerHTML='<h1>Whose opposite?</h1><p>Choose any input. The answer key allows one partner per word. An answer can make sense and still miss that key. Try light, short or right.</p><div class="row"><label>Family <select onchange="category=this.value;listWords()">'+choices(['all',...groups],category)+'</select></label><label>Signal <select onchange="filter=this.value;listWords()">'+choices(['all','hits','misses'],filter)+'</select></label></div><div class="words" id="wordlist"></div><article id="pred" class="panel"></article>';
 listWords();
}
function listWords(){
 let xs=questions.filter(([x,y,f])=>(category==='all'||category===f)&&(filter==='all'||(O.data.signal[x].rank===1)===(filter==='hits'))).map(q=>q[0]);
 if(!xs.length){el('wordlist').innerHTML='No matching questions.';el('pred').innerHTML='';return}
 if(!xs.includes(source))source=xs[0];
 buttons(xs,xs.indexOf(source),'wordlist',i=>{source=xs[i];listWords()});
 let y=answer[source];
 el('pred').innerHTML='<div class="row"><div class="title">'+source+' → '+y+'</div><button id="reverse">Swap direction</button></div>'+table(['Method','Prediction','Target rank','Next four candidates'],modes.map(k=>{const r=O.data[k][source];return [O.labels[k],val(r.top[0],y),r.rank,r.top.slice(1).join(' · ')]}))+'<p class="mini">The shared signal and the arithmetic baseline are scored on the same candidates. Live examples and the direct question are references.</p>';
 el('reverse').onclick=()=>{source=y;filter='all';explore()};
}
function gallery(){
 el('lab').innerHTML='<h1>Paint the answer</h1><p>FLUX.2 klein renders the predicted word in a short prompt with the same noun and noise seed. Images illustrate the text output. They cannot establish that the internal operation transferred to vision.</p><div id="subjects" class="words"></div><div class="tiles" id="pictures"></div><div id="caption"></div>';
 buttons(O.gallery.map(a=>a.x+' '+a.noun),picture,'subjects',i=>{picture=i;gallery()});
 const r=O.gallery[picture];
 el('pictures').innerHTML=['source','arithmetic','signal','reference'].map((k,i)=>{const [w,p]=r[k];return '<figure><img alt="'+w+' '+r.noun+'" src="'+(typeof media==='undefined'?p:media[p])+'"><figcaption><small>'+['SOURCE','ARITHMETIC','SIGNAL','ANSWER KEY'][i]+'</small><br>'+w+' '+r.noun+'</figcaption></figure>'}).join('');
 el('caption').innerHTML='<p>The six scenes were fixed before seeing the contextual scores. In five of six, the signal and arithmetic model gave the same first word. Identical prompts reuse the same JPEG. The odd phrase “not glass” is the literal baseline prediction.</p>';
}
function senses(){
 el('lab').innerHTML='<h1>Give the word a sense</h1><p>Add a topic above the word and arrow. Keep the same block, strength and two vectors. These examples were chosen after looking at errors and include training words. They do not count toward the 138.</p>'+table(['Word','Cue','Key','Cue alone','Cue + signal','Other candidates'],O.senses.map(r=>[r.x,r.topic,r.target,val(r.base.top[0],r.target),val(r.signal.top[0],r.target),r.signal.top.slice(1).join(' · ')]))+'<p>'+['base','signal'].map((k,i)=>['Cue alone','Cue + signal'][i]+' &nbsp; <b>'+O.senses.filter(r=>r[k].top[0]===r.target).length+'/20</b>').join(' &nbsp; · &nbsp; ')+'</p>';

 if(O.senses[0]?.shift7){
 const ks=['base','signal',...Array.from({length:7},(_,i)=>'shift'+(i+1))];
 el('lab').innerHTML+='<h2>Could a wrong list do it?</h2><p>These controls were added after seeing “light” switch. Both counts words where both cues retrieve the key. Raw first keeps all tokens.</p>'+table(['Condition','First / 20','Raw first','Both / 10','Weight · light','Brightness · light'],ks.map(k=>{
 const r=O.senses,ok=r.map(x=>x[k].top[0]===x.target);
 return [k,ok.filter(Boolean).length,r.filter(x=>x[k].raw===' '+x.target).length,ok.filter((v,j)=>j%2&&v&&ok[j-1]).length,val(r[0][k].top[0],'heavy'),val(r[1][k].top[0],'dark')];
 }));
 }
}
function go(i){
 view=i;
 buttons(['Scoreboard','Shuffle','Words','FLUX',...(O.senses.length?['Meanings']:[])],i,'nav',go);
 [overview,shifts,explore,gallery,senses][i]();
 window.scrollTo(0,0);
}
go(0);
document.addEventListener('click',e=>{
 if(e.target.matches('figure img')){
 const d=document.createElement('dialog');
 d.style.cssText='max-width:95vw;background:#142324;color:#fff;border:1px solid #58877d;border-radius:12px';
 d.innerHTML='<img style="width:min(77vh,80vw)" src="'+e.target.src+'"><p>'+e.target.alt+' · click to close</p>';
 d.onclick=()=>d.close();d.onclose=()=>d.remove();document.body.appendChild(d);d.showModal();
 }
});
