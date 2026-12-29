'use strict';
const src=p=>window.media?.[p]||p;
const $=id=>document.getElementById(id);
const pages=['Lighthouse','Slot atlas','Rotation','Word map','Transfer','Controls'];
const knob=[-2,-1,-.6,-.5,-.4,-.3,-.2,-.1,0,.5,1,2], levels=[-2,-1,-.6,-.35,-.1,0,.5,1,2], ids=[7,0,6,1,5,2,3,4,8];
let seed=11,page=0,ki=5,si=3,word='ancient',scene='lighthouse',idx=Object.fromEntries(D.painted.map(w=>[w,3]));
const fmt=x=>(x>0?'+':'')+x.toFixed(4), sign=x=>(x>0?'+':'')+x;
const shot=(w,i)=>'shots/'+w+'-'+seed+'-'+(w==='knob'?i:ids[i])+'.jpg';
const score=p=>D.scores[p], margin=p=>score(p).dots.modern-score(p).dots.ancient;
function labelsFor(p,base){
 const t=score(p).dots;
 return Object.keys(t).map(k=>[k,t[k]-(base?score(base).dots[k]:0)]).sort((a,b)=>b[1]-a[1]);
}
function fig(p,c){return '<figure><img alt="'+c+'" src="'+src(p)+'"><figcaption>'+c+'</figcaption></figure>'}
const seedPanel=()=>'<div class="row"><small>Noise seed</small>'+[11,37].map(n=>'<button class="'+(seed===n?'active':'')+'" onclick="seed='+n+';render()">'+n+'</button>').join('')+'</div>';
function picker(values,i,action,label){
 return '<div class="row"><label>'+label+'</label><output>'+sign(values[i])+'</output></div><input aria-label="'+label+'" type="range" min="0" max="'+(values.length-1)+'" step="1" value="'+i+'" oninput="'+action+'">';
}
function chart(xs,ys,i){
 const lo=Math.min(...ys,0)-.001,hi=Math.max(...ys,0)+.001;
 const x=k=>22+470*(xs[k]-xs[0])/(xs.at(-1)-xs[0]),y=v=>15+118*(hi-v)/(hi-lo);
 return '<svg viewBox="0 0 515 165" role="img" aria-label="Modern minus ancient cosine by strength"><path stroke="#60736f" stroke-dasharray="4 4" d="M22 '+y(0)+'H492"/><polyline fill="none" stroke="#88dfc5" stroke-width="2" points="'+ys.map((v,k)=>x(k)+','+y(v)).join(' ')+'"/>'+ys.map((v,k)=>'<circle cx="'+x(k)+'" cy="'+y(v)+'" r="'+(k===i?6:3)+'" fill="'+(k===i?'#ffbe87':'#87dfc6')+'"/>').join('')+[-2,-1,0,1,2].map(v=>'<text x="'+x(xs.indexOf(v))+'" y="158" text-anchor="middle" fill="#b1c8c0">'+v+'</text>').join('')+'</svg>';
}
function lighthouse(){
 $('app').innerHTML='<h1>What is minus ancient?</h1><p>Keep the words <b>golden · ancient · coastal · lighthouse</b> fixed. Turn the original all-position knob. Watch the windows, the tower and the coastline as you cross zero.</p>'+seedPanel()+'<div class="duo"><article><div id="hero"></div><div id="slider"></div></article><article id="readout"></article></div><div class="strip" id="film"></div><p>At −2 both seeds lose the lighthouse. Check the image before trusting a positive score. The scale is sampled more finely from −0.6 to −0.1. The curve uses actual strengths. The slider steps through saved frames.</p>';
 $('slider').innerHTML=picker(knob,ki,'ki=+this.value;hero()','Ancient knob');
 $('film').innerHTML=knob.map((v,i)=>'<button onclick="ki='+i+';hero()"><img alt="" src="'+src(shot('knob',i))+'">'+sign(v)+'</button>').join('');
 hero();
}
function hero(){
 const p=shot('knob',ki),base=shot('knob',8),m=knob.map((_,i)=>margin(shot('knob',i)));
 $('hero').innerHTML=fig(p,'Seed '+seed+'  ·  ancient '+sign(knob[ki]));
 $('slider').querySelector('output').textContent=sign(knob[ki]);
 $('slider').querySelector('input').value=ki;
 [...$('film').children].forEach((el,k)=>el.classList.toggle('active',k===ki));
 $('readout').innerHTML='<div class="kicker">SigLIP / modern − ancient</div><div class="metric">'+fmt(m[ki])+'</div><small>Change from zero knob &nbsp; '+fmt(m[ki]-m[8])+'</small>'+chart(knob,m,ki)+'<p>Above the dashed line the image scores higher for “modern.” An increase below zero still favors “ancient.” These are cosine differences, not probabilities.</p><div class="duo">'+fig(base,'Original · 0')+fig(shot('knob',0),'Far edge · −2')+'</div><small>Top labels &nbsp; '+labelsFor(p).slice(0,3).map(a=>a[0]).join(' · ')+'</small>';
}
function tiles(){
 $('app').innerHTML='<h1>Past the neutral slot</h1><p>Each tile travels from “thing” at 0 to its word at +1. Negative values continue away from the word. Compare the nearest negative text token with the image label that gains most over the same seed at zero.</p>'+seedPanel()+'<div id="all"></div><div class="grid">'+D.painted.map((w,k)=>'<article><div id="tile'+k+'"></div>'+picker(levels,idx[w],'change('+k+',+this.value)',w)+'</article>').join('')+'</div><p>At −2 these six modifiers are more alike than at +2 on both seeds. Six modifiers share a coastal lighthouse. The last two tiles replace the object itself in a golden, quiet coastal scene. SigLIP chooses among 38 labels. Weak changes can reorder them. The text search covers a much larger vocabulary.</p><h2>Do the edges converge?</h2><p>Mean SigLIP cosine across the 15 pairs of modifier images at each strength. Higher means more visually alike to SigLIP. At zero the six inputs are identical by construction. The last column shows average RGB distance on a 0–255 scale. Smaller values there mean closer pixels.</p><div id="edges"></div>';
 $('all').innerHTML=picker(levels,si,'si=+this.value;D.painted.forEach((_,k)=>change(k,si));edge()','Move all eight');
 D.painted.forEach((_,k)=>change(k,idx[D.painted[k]]));edge();
}
function edge(){
 $('all').querySelector('output').textContent=sign(levels[si]);
 $('edges').innerHTML=levels.map((v,i)=>{const a=D.edges[seed+'-'+ids[i]];return '<div class="row"><code style="width:55px">'+sign(v)+'</code><div style="width:'+a*44+'%;height:10px;background:'+(si===i?'#ffc18d':'#80cbb8')+'"></div>'+a.toFixed(3)+' <small>RGB '+D.pixels[seed+'-'+ids[i]].toFixed(1)+'</small></div>'}).join('');
}
function change(k,i){
 let w=D.painted[k],el=$('tile'+k),p=shot(w,i),b=shot(w,5),gain=labelsFor(p,b)[0];
 idx[w]=i;
 el.innerHTML='<h3>'+w+' &nbsp; <small>'+sign(levels[i])+'</small></h3>'+fig(p,'Image · '+labelsFor(p)[0][0])+'<small>Biggest gain &nbsp; '+(i===5?'baseline':gain[0]+' '+fmt(gain[1]))+'<br>Text −d &nbsp; '+D.rows[w].negative[0][0]+'</small>';
 el.parentElement.querySelector('input').value=i;
 el.parentElement.querySelector('output').textContent=sign(levels[i]);
}
function rotation(){
 $('app').innerHTML='<h1>Turn instead of stretch</h1><p>Both paths start at “thing.” The line reaches the full “ancient” state at +1. The arc reaches its direction at +1 while preserving the original length. “Modern” never enters either path.</p>'+seedPanel()+'<div class="trio" id="turn"></div>'+picker(levels,si,'si=+this.value;turn()','Travel')+'<div class="duo"><article><div class="kicker">Straight line · modern − ancient</div>'+chart(levels,levels.map((_,k)=>margin(shot('ancient',k))),si)+'</article><article><div class="kicker">Fixed radius · modern − ancient</div>'+chart(levels,levels.map((_,k)=>margin(shot('orbit',k))),si)+'</article></div><p>Each chart has its own vertical range. The dashed line marks zero. The two paths differ in angular speed as well as length. This is a within-Qwen test, distinct from fitting a rotation between two models.</p>';turn();
}
function turn(){
 $('turn').innerHTML=['ancient','orbit','modern'].map((w,k)=>{let p=shot(w,k===2?7:si);return fig(p,['Line','Arc','Modern reference'][k]+' · '+fmt(margin(p)))}).join('');
 $('app').querySelector('output').textContent=sign(levels[si]);
 if($('app').querySelectorAll('svg').length) ['ancient','orbit'].forEach((w,k)=>$('app').querySelectorAll('svg')[k].outerHTML=chart(levels,levels.map((_,j)=>margin(shot(w,j))),si));
}
const rank=(a,b)=>D.count+1-D.rows[a].ranks[b];
let pi=0;
function compass(){
 const p=D.planes[pi],a=p.a,b=p.b;
 const X=x=>250+x*193,Y=y=>222-y*193;
 const [x,y]=p.points[a];
 const points=Object.entries(p.points).map(([w,[u,v]])=>'<circle cx="'+X(u)+'" cy="'+Y(v)+'" r="3" fill="#81baa9" opacity=".6"><title>'+w+' · '+u+', '+v+'</title></circle>').join('');
 const label=(w,u,v,c)=>'<circle cx="'+X(u)+'" cy="'+Y(v)+'" r="6" fill="'+c+'"/><text text-anchor="middle" x="'+X(u)+'" y="'+(Y(v)+(v>0?-13:23))+'" fill="'+c+'" font-size="16">'+w+'</text>';
 $('compass').innerHTML='<div class="duo"><article><div class="kicker">Text plane · '+p.angle+'° apart</div><svg viewBox="0 0 500 450" role="img" aria-label="Shared and contrast axes for '+a+' and '+b+'"><circle cx="250" cy="222" r="193" stroke="#385454" fill="none"/><path d="M25 222H475M250 5V440" stroke="#45605d"/><path d="M'+X(x)+' '+Y(y)+'L'+X(-x)+' '+Y(-y)+'" stroke="#ffb584" stroke-dasharray="5 6"/><path d="M250 222L'+X(x)+' '+Y(y)+' L'+X(-x)+' '+Y(y)+'Z" stroke="#9fe7cf" fill="#98edcc0a"/>'+points+label(a,x,y,'#b7f5de')+label(b,-x,y,'#b7f5de')+label('−'+a,-x,-y,'#ffc091')+'</svg></article><article><h3>Keep the topic. Flip the difference.</h3><p>Negating '+a+' flips both axes. Moving horizontally across the triangle keeps the shared component while reversing only the contrast.</p><div class="kicker">Top hits by direction</div>'+[['shared','Both words together'],['reverse','Toward '+a],['contrast','Toward '+b]].map(([k,l])=>'<p><b>'+l+'</b><br>'+p[k].slice(0,7).map(z=>z[0]).join(' · ')+'</p>').join('')+'<small>Each plane uses both supplied words. The mirror hits the partner by construction. The other dots are projections of the remaining queries. Hover to inspect.</small></article></div>';
}
function words(){
 $('app').innerHTML='<h1>Vocabulary sanity check</h1><p>Antonyms often occur in similar contexts, so proximity is expected. These ranks measure relatedness and cannot identify opposition on their own. For 26 of these 27 hand-picked contrasts the second word is in the closest 1% to the first. The median positive rank is <b>14</b>, compared with <b>2,939</b> for the other 702 cells. Rank 1 includes the query itself.</p><select aria-label="Contrast plane" id="pair" onchange="pi=+this.value;word=D.planes[pi].a;compass();neighbors()"></select><div id="compass"></div><div class="row"><label for="pick">Explore 103 words</label><select id="pick" onchange="word=this.value;neighbors()">'+Object.keys(D.rows).sort().map(w=>'<option>'+w+'</option>').join('')+'</select></div><div id="near"></div><h2>Which words share a neighborhood?</h2><p>Brighter cells mean closer positive ranks on a logarithmic scale. Gold outlines mark proposed contrasts. Hover, focus or tap a cell for its two ranks.</p><div class="key" id="cell"></div><div class="chart"><div class="matrix" id="matrix"></div></div>';
 $('pair').innerHTML=D.planes.map((p,i)=>'<option value="'+i+'">'+p.a+' ↔ '+p.b+'</option>').join('');
 $('pair').value=pi;compass();neighbors();
 let html='<div></div>'+D.pairs.map(([,b])=>'<i>'+b+'</i>').join('');
 D.pairs.forEach(([a],i)=>{
 html+='<span>'+a+'</span>';
 D.pairs.forEach(([,b],j)=>{
 const t=1-Math.log(rank(a,b))/Math.log(D.count);
 html+='<button aria-label="'+a+' to '+b+'" class="'+(i===j?'diag':'')+'" style="background:rgba(110,235,195,'+(.055+.94*t)+')" data-a="'+a+'" data-b="'+b+'"></button>';
 });});
 $('matrix').innerHTML=html;
 const show=(a,b)=>$('cell').innerHTML='<b>'+a+' → '+b+'</b> &nbsp; +d rank '+rank(a,b).toLocaleString('en-US')+' &nbsp; / &nbsp; −d rank '+D.rows[a].ranks[b].toLocaleString('en-US');
 show('ancient','modern');
 $('matrix').onmouseover=$('matrix').onfocusin=$('matrix').onclick=e=>{let {a,b}=e.target.dataset;if(a)show(a,b)};
}
function neighbors(){
 $('pick').value=word;
 const row=D.rows[word],pair=D.pairs.find(p=>p.includes(word)),mate=pair?.find(w=>w!==word);
 $('near').innerHTML='<h2>'+word+(mate?' → '+mate+' <small> · #'+rank(word,mate)+' on +d</small>':'')+'</h2><div class="duo">'+['positive','negative'].map((k,i)=>'<article><div class="kicker">'+(i?'−d · reverse':'+d · near')+'</div>'+row[k].map(([w,v])=>'<div class="list">'+w+'<code>'+fmt(v)+'</code></div>').join('')+'</article>').join('')+'</div><small>23,789 leading-space tokens · query excluded from near list · cosine scores · '+row.tokens.length+' token(s) in query. Token fragments can appear. A reverse hit is not a dictionary antonym.</small>';
}
let donor=7,target=0;
function transfer(){
 const opts=D.pairs.map(([a,b],i)=>'<option value="'+i+'">'+a+' → '+b+'</option>').join('');
 $('app').innerHTML='<h1>Can you borrow a turn?</h1><p>Rotate “old” exactly onto “new.” Apply that same turn to “ancient” and see where “modern” ranks. The target word enters only at scoring time when the two pairs are distinct.</p><div class="row"><label for="donor">Borrow from</label><select id="donor" onchange="donor=+this.value;borrow()">'+opts+'</select><label for="target">Test on</label><select id="target" onchange="target=+this.value;borrow()">'+opts+'</select></div><div id="borrow"></div>';
 borrow();
}
function borrow(){
 $('donor').value=donor;$('target').value=target;
 const [a,b]=D.pairs[target],r=D.transfer[donor][target],before=rank(a,b);
 $('borrow').innerHTML='<div class="duo"><article><div class="kicker">'+b+' / rank among 23,789 tokens</div><div class="metric">#'+before+' → #'+r.rank+'</div><p>'+(donor===target?'Calibration only. This turn was built from the answer.':'Lower is closer. The source turns '+r.angle+'° because only its projection onto the donor plane moves.')+'</p><b>Closest after the turn</b><p>'+r.near.join(' · ')+'</p></article><article><div class="kicker">All other turns / '+a+' → '+b+'</div>'+D.pairs.map(([x,y],j)=>[x+' → '+y,D.transfer[j][target].rank,j]).filter(z=>z[2]!==target).sort((a,b)=>a[1]-b[1]).map(([label,n,j])=>'<div class="list"><span class="'+(j===donor?'mint':'')+'">'+label+'</span><code>#'+n+'</code></div>').join('')+'</article></div><p>All 27 turns preserve length and leave directions outside their own plane untouched. An equal-angle step along new minus old put modern at rank 11, close to rank 10 for rotation. These are geometric lookups inside one vocabulary. No Qwen generation, image scoring or cross-model alignment is involved.</p>';
}
function controls(){
 $('app').innerHTML='<h1>Does the default look modern?</h1><p>Free prompts, matching noise. Compare subtracting “ancient” from an explicitly ancient scene with the same operation on a plain scene, then with adding “modern.” Numbers show the modern minus ancient image margin.</p>'+seedPanel()+'<br><div class="row">'+['lighthouse','bridge','house'].map(s=>'<button data-scene="'+s+'" class="'+(scene===s?'active':'')+'">'+s+'</button>').join('')+'</div><div class="trio">'+['Plain','Ancient prompt','Ancient prompt − ancient','Plain − ancient','Plain + modern','Modern prompt'].map((c,i)=>{let p='frames/'+scene+'-'+seed+'-'+i+'.jpg';return fig(p,c+' · '+fmt(margin(p)))}).join('')+'</div><p>Only this page uses ordinary prompts. Each knob has magnitude 1 at block 7, with all positions and all three readouts enabled. The word “modern” is absent from both negative conditions.</p>';
 document.querySelectorAll('[data-scene]').forEach(b=>b.onclick=()=>{scene=b.dataset.scene;controls()});
}
function render(){
 $('nav').innerHTML=pages.map((p,i)=>'<button class="'+(i===page?'active':'')+'" onclick="page='+i+';render()">'+p+'</button>').join('');
 [lighthouse,tiles,rotation,words,transfer,controls][page]();
}
render();
document.addEventListener('click',e=>{
 if(e.target.matches('figure img')){
 const dialog=document.createElement('dialog');
 dialog.style.cssText='max-width:95vw;background:#142324;color:#fff;border:1px solid #58877d;border-radius:12px';
 dialog.innerHTML='<img style="width:min(77vh,80vw)" src="'+e.target.src+'"><p>'+e.target.alt+' · click to close</p>';
 dialog.onclick=()=>dialog.close();dialog.onclose=()=>dialog.remove();
 document.body.appendChild(dialog);dialog.showModal();
 }
});
