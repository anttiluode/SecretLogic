'use strict';
const el=id=>document.getElementById(id);
let object='bridge',seed=11,mode='old-new';
const key=()=>object+'_'+seed;
const modes=Object.keys(B.labels);
const file=k=>typeof media==='undefined'?(/_(offset|endpoint)$/.test(k)?'matched/':'turns/')+k+'.jpg':media[k];
function value(c,m){
 const r=B.scores[c+'_'+m];
 return 1000*(r.modern-r.ancient);
}
const fmt=x=>(x>0?'+':'')+x.toFixed(2);
const delta=(c,m)=>value(c,m)-value(c,'ancient');
function slide(n){
 el('before').style.clipPath='inset(0 '+(100-n)+'% 0 0)';
 el('rule').style.left=n+'%';
 document.querySelectorAll('input').forEach(a=>a.value=n);
}
function options(items,active,id,choose){
 el(id).innerHTML=items.map(x=>'<button class="'+(x===active?'on':'')+'">'+x+'</button>').join(' ');
 [...el(id).children].forEach((a,i)=>a.onclick=()=>{choose(items[i]);draw()});
}
function bars(values){
 const scale=Math.max(.01,...values.map(v=>Math.abs(v[1])));
 return values.map(([label,n])=>'<div class="line"><span>'+label+'</span><div class="bar '+(n<0?'neg':'')+'" style="width:'+100*Math.abs(n)/scale+'%"></div><code>'+fmt(n)+'</code></div>').join('');
}
function draw(){
 options(['lighthouse','bridge','house'],object,'objects',v=>object=v);
 options([11,37,83],seed,'seeds',v=>seed=v);
 const c=key();
 el('right').textContent=B.labels[mode].toUpperCase();
 el('before').src=file(c+'_ancient');
 el('after').src=file(c+'_'+mode);
 el('leftscore').textContent=fmt(value(c,'ancient'));
 el('rightscore').textContent=fmt(value(c,mode));
 el('thumbs').innerHTML=modes.map(m=>'<button class="'+(mode===m?'on':'')+'"><img alt="" src="'+file(c+'_'+m)+'">'+B.labels[m]+'</button>').join('');
 [...el('thumbs').children].forEach((b,i)=>b.onclick=()=>{mode=modes[i];draw()});
 const changeIn=w=>1000*(B.scores[c+'_'+mode][w]-B.scores[c+'_ancient'][w]);
 el('components').textContent=B.labels[mode]+' vs unchanged · modern '+fmt(changeIn('modern'))+' · ancient '+fmt(changeIn('ancient'));
 el('bars').innerHTML=bars(modes.slice(1).map(m=>[B.labels[m],delta(c,m)]));
}
const average=m=>B.cases.reduce((s,c)=>s+delta(c,m),0)/B.cases.length;
el('results').innerHTML='<p><b>'+(B.passed?'Passed all five planned checks. Both simpler follow-ups did better on average.':'Missed the planned threshold.')+'</b> Mean changes from the ancient baseline were '+modes.slice(1,6).map(m=>B.labels[m]+' <span class="chip">'+fmt(average(m))+'</span>').join(' &nbsp; · &nbsp; ')+'.</p>';
el('checks').innerHTML=B.tests.map(([t,k,n])=>'<div class="row"><span>'+t+'</span><span class="'+(k<n?'chip':'')+'">'+k+' / '+n+' needed</span></div><hr>').join('');
el('across').innerHTML=bars(B.cases.map(c=>['<button style="font-size:12px;padding:5px 8px">'+c.replace('_',' · ')+'</button>',delta(c,'old-new')]));
[...el('across').querySelectorAll('button')].forEach((b,i)=>b.onclick=()=>{
 const [o,s]=B.cases[i].split('_');object=o;seed=Number(s);mode='old-new';draw();slide(50);window.scrollTo(0,0);
});
el('geometry').innerHTML='<p>Subtract the “thing” slot as an origin. Only the component in the donor plane turns. The ancient and modern vectors start '+B.angles.base_angle.toFixed(2)+'° apart. The donor angle and the actual movement of ancient can be very different.</p>'+modes.slice(1,5).map(m=>{
 const r=B.angles[m];
 return '<div class="row"><b>'+B.labels[m]+'</b><span>Turn '+r.turn.toFixed(2)+'°</span><span>Movement '+r.movement.toFixed(2)+'°</span><span class="chip">To modern '+r.modern_angle.toFixed(2)+'°</span></div><hr>';
}).join('');
slide(50);draw();

if(B.labels.endpoint){
 el('follow').innerHTML='<h2>Does a simpler step work?</h2><p>After inspecting the first bridge, we added two comparisons. Both move ancient through the same angle and preserve the same radius. One uses the direction new minus old. The other heads toward new alone. Use the last two thumbnails above to inspect them.</p>'+bars(['old-new','offset','endpoint'].map(m=>[B.labels[m],average(m)]))+'<p class="mini">Mean change from unchanged across nine cases. Forward beats the offset in '+B.cases.filter(c=>delta(c,'old-new')>delta(c,'offset')).length+' of 9 and the endpoint in '+B.cases.filter(c=>delta(c,'old-new')>delta(c,'endpoint')).length+' of 9. These comparisons were outside the original decision.</p>';
}
