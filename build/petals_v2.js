/* ================= PETALS (v2: one canvas, depth + sway + tumble) ================= */
const cv=document.createElement('canvas'),c2=cv.getContext('2d');fx.appendChild(cv);
let FW=0,FH=0,DPR=1;
function fitCanvas(){DPR=Math.min(devicePixelRatio||1,2);FW=fx.clientWidth;FH=fx.clientHeight;cv.width=FW*DPR;cv.height=FH*DPR}
addEventListener("resize",fitCanvas);fitCanvas();
function sprite(kind,soft){
  const S=64,o=document.createElement('canvas');o.width=o.height=S;const g=o.getContext('2d');
  if(soft){g.filter='blur(2px)'}
  g.translate(S/2,S/2);
  if(kind==='rice'){const gr=g.createLinearGradient(0,-14,0,14);gr.addColorStop(0,'#ffe07a');gr.addColorStop(1,'#e2a116');g.fillStyle=gr;g.beginPath();g.ellipse(0,0,6,14,0,0,7);g.fill();return o}
  const col={dark:['#c8283c','#6e0c1d'],light:['#ff4a50','#b8162a'],wax:['#b23a4c','#5e1020']}[kind];
  const gr=g.createRadialGradient(-6,-8,2,0,0,26);gr.addColorStop(0,col[0]);gr.addColorStop(1,col[1]);
  g.fillStyle=gr;g.beginPath();g.moveTo(-22,0);g.bezierCurveTo(-16,-20,14,-22,22,-2);g.bezierCurveTo(12,14,-12,18,-22,0);g.fill();
  g.strokeStyle='rgba(255,255,255,.18)';g.lineWidth=1.2;g.beginPath();g.moveTo(-16,2);g.quadraticCurveTo(0,-4,16,-2);g.stroke();
  return o;
}
const SPR={};['dark','light','wax','rice'].forEach(k=>{SPR[k]=sprite(k,false);SPR[k+'_s']=sprite(k,true)});
const parts=[];
function add(o){if(parts.length>600)return;parts.push(Object.assign({x:Math.random()*FW,y:-20,z:.5+Math.random()*.7,vx:0,vy:0,rot:Math.random()*6.3,vr:(Math.random()-.5)*2.4,flip:Math.random()*6.3,vf:2+Math.random()*3,ph:Math.random()*6.3,sw:.6+Math.random()*1.2,kind:'dark',age:0,ttl:30,drag:0,fadeAt:0},o))}
function petal(kind='',burst=false){add({kind:kind==='rice'?'rice':kind==='light'?'light':'dark',y:burst?-10-Math.random()*240:-20,vy:burst?160:20,tv:burst?2.8:1})}
setInterval(()=>{if(!document.hidden)petal(Math.random()<.25?'light':'')},1300);
const shower=(n,rice)=>{for(let k=0;k<n;k++)setTimeout(()=>petal(rice&&k%2?'rice':(k%3?'':'light'),true),k*22)};
function burst(cx,cy,n=46){for(let k=0;k<n;k++){const a=Math.random()*6.283,sp=260+Math.random()*420;add({kind:'wax',x:cx,y:cy,z:.7+Math.random()*.6,vx:Math.cos(a)*sp,vy:Math.sin(a)*sp*.6-80,drag:3.2,ttl:2.4,fadeAt:1.4,vr:(Math.random()-.5)*10})}}
let last=performance.now();
(function tick(now){
  const dt=Math.min(.05,(now-last)/1000);last=now;
  c2.setTransform(DPR,0,0,DPR,0,0);c2.clearRect(0,0,FW,FH);
  for(let i=parts.length-1;i>=0;i--){
    const p=parts[i];p.age+=dt;
    const term=(p.kind==='rice'?150:55)*p.z*(p.tv||1);
    p.vx-=p.vx*Math.min(1,p.drag*dt);
    p.vy+=(p.vy<term?140:-p.drag*p.vy)*dt; if(p.drag)p.vy-=p.vy*Math.min(1,p.drag*.4*dt);
    p.x+=(p.vx+Math.sin(p.age*p.sw+p.ph)*24*p.z)*dt;p.y+=p.vy*dt;
    p.rot+=p.vr*dt;p.flip+=p.vf*dt;
    let al=p.z>1?1:.55+.45*p.z; if(p.fadeAt&&p.age>p.fadeAt)al*=Math.max(0,1-(p.age-p.fadeAt)/(p.ttl-p.fadeAt));
    if(p.y>FH+40||p.age>p.ttl||al<=0){parts.splice(i,1);continue}
    const sz=(p.kind==='rice'?9:18)*p.z, img=SPR[p.kind+(p.z<.75?'_s':'')];
    c2.globalAlpha=al;c2.save();c2.translate(p.x,p.y);c2.rotate(p.rot);c2.scale(Math.cos(p.flip)*.8+.2*Math.sign(Math.cos(p.flip)||1),1);
    c2.drawImage(img,-sz,-sz,sz*2,sz*2);c2.restore();
  }
  c2.globalAlpha=1;requestAnimationFrame(tick);
})(last);

