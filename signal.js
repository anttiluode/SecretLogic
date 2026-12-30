'use strict';
const $=id=>document.getElementById(id);
let scene='story',layer=4,head=1,band=9,metric=0,task=1;
const fmt=v=>v.toFixed(3);
const avg=a=>a.reduce((x,y)=>x+y,0)/a.length;
const pct=v=>(100*v).toFixed(1)+'%';
const axis=Array.from({length:16},(_,i)=>i);
const table=(hs,rows)=>'<div class="scroll"><table><thead><tr>'+hs.map(h=>'<th>'+h+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
function choose(id,labels,k,fn){
 $(id).innerHTML=labels.map((v,i)=>'<button class="'+(k===i?'on':'')+'">'+v+'</button>').join('');
 [...$(id).children].forEach((b,i)=>b.onclick=()=>fn(i));
}
const lines=(data,width,height,xstep,pad=12)=>data.map(([a,c],i)=>'<polyline points="'+a.map((v,j)=>(pad+j*xstep)+','+(height*(1-v)+12)).join(' ')+'" fill="none" stroke="'+c+'" stroke-width="'+(i?2:1.6)+'" stroke-linejoin="round"/>').join('');
const waves={};
function eq(){
 $('lab').innerHTML='<h1>Is attention an EQ?</h1><p>Freeze a head’s attention weights. Feed a wave into one value channel and listen across token positions. The difference between orange and mint tells you how much the head changes the shape of the signal.</p><div class="row"><div id="inputs" class="stripe"></div><div class="stripe" id="presets"></div></div><div class="duo"><article class="panel"><div class="row"><strong id="head"></strong><small>QWEN3 · 1.7B</small></div><div id="curve"></div><div class="row"><code>Total output</code><b>Same frequency</b><span style="color:#a7abbb">Two-tap average</span></div><hr style="border:0;border-bottom:1px solid #465357"><div id="tone" class="row"></div><input id="f" aria-label="Input frequency" min="0" max="9" type="range"><div id="wave"></div><div class="row"><span style="color:#a7abbb">Input cosine</span><code>Measured output</code></div><div id="values"></div></article><article class="panel"><div class="row"><strong>448 HEADS</strong><select id="measure" aria-label="Heatmap"><option>Total gain</option><option>Same frequency</option><option>Other-bin power</option></select></div><p class="mini">Select a cell. Layers run down, heads across. Brighter means larger, on a 0–1 scale.</p><div class="matrix" id="matrix"></div><p class="mini" id="mass"></p></article></div><h2>Do late layers pass more detail?</h2><p>Each cell below averages the three fastest inputs across heads in a layer group. Orange is total RMS gain. Mint is amplitude left in the original frequency bin.</p><div id="summary"></div><p>The story gives more output at the top, yet less of the original fast wave survives at its own frequency. Repeating “light” reverses the total-gain trend. These measurements do not establish that concepts arrive blurry and are sharpened later.</p><details><summary>What is being measured?</summary><p>The 128-token input gives each head a causal mixing matrix A. We multiply A by ten complex sinusoids. The scope shows the real component. Total gain is the RMS magnitude of the output. Same frequency is the magnitude of the matching Fourier coefficient. DC measures the constant component. Off-bin power includes DC. Fixed circular filters preserve a tone’s frequency. Causal boundaries alone can spread energy. No value or output projections, feed-forward blocks, or residual additions are included.</p><p>Test story, repeated to fill 128 tokens &nbsp; '+E.story+'</p></details>';
 $('f').value=band;$('f').oninput=e=>{band=+e.target.value;paint()};
 $('measure').selectedIndex=metric;$('measure').onchange=e=>{metric=e.target.selectedIndex;paint()};
 $('summary').innerHTML=table(['Input','Early · 0–8','Middle · 9–18','Late · 19–27'],Object.entries(E.data).map(([name,d])=>[name,...[[0,9],[9,19],[19,28]].map(([a,b])=>{
 const values=d.curves.slice(a,b).flat().flatMap(c=>c.slice(-3));
 return '<code>'+fmt(avg(values.map(v=>v[0])))+'</code> / <b>'+fmt(avg(values.map(v=>v[1])))+'</b>';
 })]));
 paint();
}
function paint(){
 const d=E.data[scene],c=d.curves[layer][head],f=E.bins[band];
 choose('inputs',['Story','Shuffled','Repeated'],Object.keys(E.data).indexOf(scene),k=>{scene=Object.keys(E.data)[k];paint()});
 const presets=[[4,1],[0,3],[15,3],[19,4]];
 choose('presets',['Smoothing','Self · L0H3','Delay-like','Redistribution'],presets.findIndex(([l,h])=>l===layer&&h===head),k=>{[layer,head]=presets[k];paint()});
 $('head').textContent='L'+layer+'H'+head+'  /  '+scene.toUpperCase();
 let grid=[0,.25,.5,.75,1].map(v=>'<path stroke="#334646" d="M32 '+(12+145*(1-v))+'H554"/><text fill="#9badab" font-size="12" y="'+(16+145*(1-v))+'">'+v+'</text>').join('');
 $('curve').innerHTML='<svg viewBox="0 0 580 202">'+grid+'<path stroke="#ffe2aa" opacity=".6" d="M'+(32+58*band)+' 6v155"/>'+lines([[E.controls.average.map(v=>v[0]),'#8a91a1'],[c.map(v=>v[0]),'#ffc18c'],[c.map(v=>v[1]),'#88e6c6']],580,145,58,32)+E.bins.map((v,i)=>'<text fill="'+(band===i?'#ffbf90':'#aec2bd')+'" text-anchor="middle" x="'+(32+i*58)+'" y="177">'+v+'</text>').join('')+'<text x="290" y="199" text-anchor="middle" font-size="13" fill="#abc0bb">cycles per 128 tokens · sampled bins</text></svg>';
 $('tone').innerHTML='<b>'+f+' cycles</b><span>'+(128/f).toFixed(1)+' tokens per cycle</span>';
 if(!waves[scene])waves[scene]=Int8Array.from(atob(d.waves),v=>v.charCodeAt(0));
 const start=((layer*16+head)*10+band)*128;
 const y=Array.from(waves[scene].slice(start,start+128),v=>v/127);
 const a=y.map((_,i)=>Math.cos(2*Math.PI*f*i/128));
 $('wave').innerHTML='<svg viewBox="0 0 580 142"><path stroke="#506664" d="M10 70H570"/>'+lines([[a,'#818797'],[y,'#ffc18c']],580,58,556/127)+'</svg>';
 $('values').innerHTML='<p class="mini">Total <code>'+fmt(c[band][0])+'</code> · Same frequency <b>'+fmt(c[band][1])+'</b> · Constant component '+fmt(d.dc[layer][head][band])+'</p>';
 $('mass').textContent='Mean attention to self '+pct(d.self[layer][head])+' · previous '+pct(d.previous[layer][head])+' · first token '+pct(d.first[layer][head]);
 $('matrix').innerHTML='<span></span>'+axis.map(j=>'<span>'+j+'</span>').join('')+d.curves.map((row,l)=>'<span>L'+l+'</span>'+row.map((z,h)=>'<button class="'+(l===layer&&h===head?'selected':'')+'" title="L'+l+'H'+h+' · '+fmt(z[band][metric])+'" aria-label="L'+l+'H'+h+'" style="background:rgba(127,239,205,'+(.055+.94*z[band][metric])+')" onclick="layer='+l+';head='+h+';paint()"></button>').join('')).join('');
}
let mode='fixed';
const outcome=(r,k)=>mode==='fixed'?r[k].first:r[k];
const names=Object.keys(C.tasks);
function compute(n){
 const rows=C.tasks[n];
 const pred=mode==='fixed'?rows:F.data[mode][n];
 return rows.map((r,i)=>{
 const p=pred[i],a=outcome(p,'first'),b=outcome(p,'reverseFirst'),y=outcome(p,'chain'),z=outcome(p,'reverse');
 return {...r,p:a,q:b,f:y,r:z,ok:a===r.a&&y===r.y,rev:b===r.b&&z===r.y};
 });
}
const cell=(w,target)=>'<span class="'+(w===target?'good':'bad')+'">'+w+'</span>';
function compositions(){
 $('lab').innerHTML='<h1>Can the operations compose?</h1><p>First ask for the opposite of “win.” Feed the first eligible answer into a fresh past-tense query. A strict hit needs both <b>lose</b> and <b>lost</b>. The reverse path asks for <b>won</b>, then <b>lost</b>.</p><div id="mode" class="stripe"></div><p id="method" class="mini"></p><div id="scores"></div><h2>Follow a word</h2><div class="stripe" id="tasks"></div><p>Mint matches the specified answer at that step. Peach marks a mismatch. A round trip can still return to the start through an unexpected intermediate word.</p><div id="path"></div><h2>Two more task signals</h2><div id="extras"></div><details><summary>How are the steps scored?</summary><p>Each query uses a newline, the input word and an arrow. Keep the highest ranked token from the same 23,789 leading-space candidates, including the input. The first output becomes the word in a separate second call. Green therefore demonstrates a decoded chain, not two instructions executing invisibly inside a single forward pass. Each route is compared with one answer key. Some words have legitimate alternatives.</p><p>Two signals added together commute by construction. The fixed sum and half sum use the original settings. The calibrated one-pass run applies the two changes at their selected blocks. All one-call outputs are scored only on the final answer. A second application of opposite in a new call is different from doubling its gain in one call.</p></details><h2>One call, no intermediate word</h2>'+table(['Task','Bare arrow','Fixed sum','Fixed half sum','Calibrated'],names.map(n=>[n,...['bare','sum','half'].map(k=>C.tasks[n].filter(r=>r[k].first===r.y).length+' / 12'),F.once[n].filter((r,i)=>r.first===C.tasks[n][i].y).length+' / 12']));
 const opts=['fixed','tuned','live'];
 choose('mode',['Original settings','Calibrated follow-up','Live examples'],opts.indexOf(mode),i=>{mode=opts[i];compositions()});
 $('method').textContent=mode==='fixed'?'Use the opposite settings for every signal. Block 19, gain 1.5.':mode==='live'?'Give Qwen eight examples at each step. No internal intervention.':'Separate development words selected these block / gain settings after the first experiment. '+Object.entries(F.chosen).map(([k,v])=>k+' '+v.join(' / ')).join(' · ')+'. Opposite and Specific keep 19 / 1.5.';
 $('scores').innerHTML=table(['Task · 12 each','First step','Strict chain','Strict reverse','Final only'],names.map(n=>{const a=compute(n);return [n,...[r=>r.p===r.a,r=>r.ok,r=>r.rev,r=>r.f===r.y].map(fn=>a.filter(fn).length)]}));
 choose('tasks',names,task,(i=>{task=i;compositions()}));
 $('path').innerHTML=table(['Word','Forward path','Reverse path','Key · forward','Sum · fixed','One pass · tuned'],compute(names[task]).map((r,i)=>[r.x,cell(r.p,r.a)+' → '+cell(r.f,r.y),cell(r.q,r.b)+' → '+cell(r.r,r.y),r.a+' → '+r.y,cell(r.sum.first,r.y),cell(F.once[names[task]][i].first,r.y)]));
 $('extras').innerHTML=table(['Task','Input','Prediction','Reference'],Object.entries(C.more).flatMap(([k,g])=>g.map((r,i)=>{const a=mode==='fixed'?r.first:F.data[mode][k][i];return [k,r.x,r.key?cell(a,r.key):a,r.key||'open-ended']})));
}
function go(i){
 choose('nav',['Ten-band EQ','Compose operations'],i,go);
 [eq,compositions][i]();
 window.scrollTo(0,0);
}
go(0);
