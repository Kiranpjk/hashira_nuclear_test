/* ================= PETALS ================= */
function petal(kind='',burst=false){
  const p=document.createElement('div');p.className='p '+kind;
  const s=kind==='rice'?4+Math.random()*3:10+Math.random()*12;
  p.style.width=s+'px';p.style.height=(kind==='rice'?s*2.2:s*.8)+'px';
  p.style.left=Math.random()*100+'%';
  if(burst)p.style.top=(-10-Math.random()*240)+'px';
  p.style.setProperty('--dx',(Math.random()*140-70)+'px');
  const d=burst?2.6+Math.random()*2.4:9+Math.random()*8;
  p.style.animationDuration=d+'s';
  const i=document.createElement('i');i.style.animationDuration=(.8+Math.random()*1.4)+'s';
  i.style.setProperty('--r0',(Math.random()*360)+'deg');i.style.setProperty('--r1',(Math.random()*360+180)+'deg');
  p.appendChild(i);fx.appendChild(p);setTimeout(()=>p.remove(),d*1000+100);
}
setInterval(()=>{if(!document.hidden)petal(Math.random()<.25?'light':'')},1300);
const shower=(n,rice)=>{for(let k=0;k<n;k++)setTimeout(()=>petal(rice&&k%2?'rice':(k%3?'':'light'),true),k*22)};
function burst(cx,cy,n=46){ // petals scatter out from a point, then drift down and fade
  for(let k=0;k<n;k++){
    const b=document.createElement('div');b.className='bp';fx.appendChild(b);
    const a=Math.random()*Math.PI*2,r=60+Math.random()*170,dx=Math.cos(a)*r,dy=Math.sin(a)*r*.6;
    const rot=Math.random()*720-360,s=.6+Math.random()*.8,d=1500+Math.random()*900;
    b.animate([{transform:`translate(${cx}px,${cy}px) scale(${s}) rotate(0)`,opacity:1},
               {transform:`translate(${cx+dx}px,${cy+dy}px) scale(${s}) rotate(${rot*.5}deg)`,opacity:.9,offset:.35},
               {transform:`translate(${cx+dx*1.15}px,${cy+dy+160}px) scale(${s*.9}) rotate(${rot}deg)`,opacity:0}],
              {duration:d,easing:'cubic-bezier(.2,.7,.4,1)',fill:'forwards'}).onfinish=()=>b.remove();
  }
}

