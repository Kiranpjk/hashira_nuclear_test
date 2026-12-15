/* ================= MUSIC =================
   If a file named music.mp3 sits next to this page it is used.
   Otherwise a soft Carnatic-style piece is played live: tanpura drone,
   a bansuri-like flute in raga Mohanam, temple bells and a gentle mridangam. */
const audio=$('#audio'),mBtn=$('#music');
let AC,master,verb,useFile=false,started=false,timer,nextT=0,step=0;
const BASE=146.83; // D3 = Sa
const hz=s=>BASE*Math.pow(2,s/12);
function ctx(){
  if(AC)return AC;
  AC=new (window.AudioContext||window.webkitAudioContext)();
  master=AC.createGain();master.gain.value=0;
  const comp=AC.createDynamicsCompressor();comp.threshold.value=-18;comp.ratio.value=3;
  verb=AC.createConvolver();const len=AC.sampleRate*3.2,ir=AC.createBuffer(2,len,AC.sampleRate);
  for(let c=0;c<2;c++){const d=ir.getChannelData(c);for(let i=0;i<len;i++)d[i]=(Math.random()*2-1)*Math.pow(1-i/len,3.2)}
  verb.buffer=ir;const wet=AC.createGain();wet.gain.value=.38;
  master.connect(comp);verb.connect(wet).connect(comp);comp.connect(AC.destination);
  return AC;
}
function out(node,send=.5){node.connect(master);const s=AC.createGain();s.gain.value=send;node.connect(s).connect(verb)}
function bell(t,f=880,v=.22,dur=4){
  [[1,1],[2.76,.45],[5.4,.22],[8.9,.1]].forEach(([r,a])=>{
    const o=AC.createOscillator(),g=AC.createGain();o.type='sine';o.frequency.value=f*r;
    g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v*a,t+.005);g.gain.exponentialRampToValueAtTime(.0001,t+dur/r**.4);
    o.connect(g);out(g,.7);o.start(t);o.stop(t+dur);
  });
}
function tanpura(t,f){ // bright pluck with slow decay and slight buzz
  const g=AC.createGain(),lp=AC.createBiquadFilter();lp.type='lowpass';lp.frequency.setValueAtTime(3200,t);lp.frequency.exponentialRampToValueAtTime(900,t+3);
  [0,-4,4].forEach(d=>{const o=AC.createOscillator();o.type='sawtooth';o.frequency.value=f;o.detune.value=d;o.connect(lp);o.start(t);o.stop(t+4.2)});
  g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(.05,t+.02);g.gain.exponentialRampToValueAtTime(.0008,t+4);
  lp.connect(g);out(g,.5);
}
function flute(t,f,dur,prevF){
  const o=AC.createOscillator(),o2=AC.createOscillator(),g=AC.createGain(),vib=AC.createOscillator(),vg=AC.createGain(),lp=AC.createBiquadFilter();
  o.type='sine';o2.type='triangle';lp.type='lowpass';lp.frequency.value=2600;
  if(prevF){o.frequency.setValueAtTime(prevF,t);o.frequency.exponentialRampToValueAtTime(f,t+.09);o2.frequency.setValueAtTime(prevF*2,t);o2.frequency.exponentialRampToValueAtTime(f*2,t+.09)}
  else{o.frequency.value=f;o2.frequency.value=f*2}
  vib.frequency.value=5.2;vg.gain.setValueAtTime(0,t);vg.gain.linearRampToValueAtTime(f*.012,t+Math.min(dur,.9));
  vib.connect(vg);vg.connect(o.frequency);
  const g2=AC.createGain();g2.gain.value=.18;o2.connect(g2).connect(lp);o.connect(lp);
  // breath noise
  const nb=AC.createBuffer(1,AC.sampleRate*.3,AC.sampleRate),nd=nb.getChannelData(0);for(let i=0;i<nd.length;i++)nd[i]=Math.random()*2-1;
  const n=AC.createBufferSource();n.buffer=nb;const bp=AC.createBiquadFilter();bp.type='bandpass';bp.frequency.value=f*2;bp.Q.value=3;const ng=AC.createGain();
  ng.gain.setValueAtTime(.025,t);ng.gain.exponentialRampToValueAtTime(.0001,t+.25);n.connect(bp).connect(ng).connect(g);n.start(t);
  g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(.11,t+.06);g.gain.setValueAtTime(.11,t+dur-.12);g.gain.linearRampToValueAtTime(0,t+dur+.05);
  lp.connect(g);out(g,.6);
  [o,o2,vib].forEach(x=>{x.start(t);x.stop(t+dur+.1)});
}
function drum(t,kind){ // soft mridangam: thom (low) / nam (ringing)
  const o=AC.createOscillator(),g=AC.createGain();
  if(kind==='thom'){o.frequency.setValueAtTime(140,t);o.frequency.exponentialRampToValueAtTime(70,t+.25);g.gain.setValueAtTime(.18,t);g.gain.exponentialRampToValueAtTime(.001,t+.35)}
  else{o.frequency.value=hz(12)*2;g.gain.setValueAtTime(.05,t);g.gain.exponentialRampToValueAtTime(.001,t+.5)}
  o.connect(g);out(g,.3);o.start(t);o.stop(t+.6);
}
// Mohanam: S R G P D (0 2 4 7 9). [semitones from Sa (D3)… melody sits an octave up], beats. null = rest
const S=12,R=14,G=16,P=19,D=21,S2=24,R2=26,G2=28;
const tune=[[S2,1],[D,.5],[P,.5],[G,1],[P,1],[D,2],[null,1],
            [P,1],[G,.5],[R,.5],[S,1],[R,1],[G,2],[null,1],
            [G,.5],[P,.5],[D,1],[S2,1],[R2,.5],[S2,.5],[D,1],[P,2],[null,.5],[G,.5],
            [P,1],[D,.5],[P,.5],[G,1],[R,1],[S,3],[null,1],
            [S2,1.5],[R2,.5],[G2,1],[R2,1],[S2,1],[D,1],[S2,2],[null,1],
            [D,1],[P,.5],[G,.5],[P,1],[D,1],[S2,1],[D,.5],[P,.5],[G,2],[null,1],
            [R,1],[G,1],[P,1],[G,.5],[R,.5],[S,4],[null,2]];
const BEAT=60/66;
let ti=0,beatN=0,lastF=0,tanT=0,tanI=0;
function schedule(){
  const now=AC.currentTime;
  while(tanT<now+1.2){const n=[7,12,12,0][tanI++%4];tanpura(tanT,hz(n-12)*2);tanT+=1.1}
  while(nextT<now+1.2){
    const [n,b]=tune[ti%tune.length];const d=b*BEAT;
    if(n!==null){const f=hz(n);flute(nextT,f,d*.96,lastF&&Math.abs(Math.log2(f/lastF))<.5?lastF:0);lastF=f}else lastF=0;
    // drum on each beat that this note covers
    for(let k=0;k<b;k+=1){const bt=nextT+k*BEAT;const pos=(beatN+k)%8;if(pos===0||pos===5)drum(bt,'thom');else if(pos===3||pos===6)drum(bt,'nam')}
    if(ti%tune.length===0)bell(nextT,hz(24)*2,.12,5);
    beatN+=b;nextT+=d;ti++;
  }
}
function play(){
  if(useFile){audio.play().then(()=>mBtn.classList.add('playing')).catch(()=>{});return}
  ctx();AC.resume();
  if(!started){started=true;nextT=tanT=AC.currentTime+.3;timer=setInterval(schedule,200)}
  master.gain.cancelScheduledValues(AC.currentTime);master.gain.setTargetAtTime(.55,AC.currentTime,.6);
  mBtn.classList.add('playing');
}
function pause(){
  if(useFile){audio.pause()}else if(AC){master.gain.setTargetAtTime(0,AC.currentTime,.25);setTimeout(()=>{if(!mBtn.classList.contains('playing'))AC.suspend()},900)}
  mBtn.classList.remove('playing');
}
mBtn.onclick=()=>mBtn.classList.contains('playing')?pause():play();
fetch('music.mp3',{method:'HEAD'}).then(r=>{if(r.ok){useFile=true;audio.src='music.mp3'}}).catch(()=>{});
document.addEventListener('visibilitychange',()=>{if(!AC||useFile)return;document.hidden?AC.suspend():mBtn.classList.contains('playing')&&AC.resume()});

