/* 歩いてトレジャー BGM：Web Audio で合成するオーケストラ風の小曲（音声ファイルなし）
   楽器：フルート（主旋律）・クラリネット・弦楽合奏・チェロ/コントラバス・ホルン・ピチカート・ハープ・チェレスタ・ティンパニ
   和声はカノン進行（I–V–vi–iii–IV–I–IV–V）。旋律はすべてオリジナル。 */
window.Orch=(()=>{
const mtof=m=>440*Math.pow(2,(m-69)/12);
const cache=new WeakMap();
function K(c){if(!cache.has(c)){const L=c.sampleRate*2,b=c.createBuffer(1,L,c.sampleRate),d=b.getChannelData(0);for(let i=0;i<L;i++)d[i]=Math.random()*2-1;
  const pw=a=>c.createPeriodicWave(new Float32Array(a.length),new Float32Array(a));
  cache.set(c,{noise:b,flute:pw([0,1,.32,.1,.04,.015]),clar:pw([0,1,.02,.45,.02,.22,.01,.1,0,.05])})}return cache.get(c)}
function pan(c,out,p){const s=c.createStereoPanner();s.pan.value=p;s.connect(out);return s}
function env(g,t,d,a,v,r){g.setValueAtTime(0,t);g.linearRampToValueAtTime(v,t+Math.min(a,d*.8));g.setValueAtTime(v,t+Math.max(Math.min(a,d*.8),d-.02));g.linearRampToValueAtTime(v*.8,t+d);g.linearRampToValueAtTime(0,t+d+r)}
function lp(c,f,q=.5){const x=c.createBiquadFilter();x.type='lowpass';x.frequency.value=f;x.Q.value=q;return x}
function vib(c,param,t,rate,depth,delay,end){const o=c.createOscillator(),g=c.createGain();o.frequency.value=rate;g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(depth,t+delay);o.connect(g).connect(param);o.start(t);o.stop(end)}
/* --- 楽器 --- */
const I={
  flute(c,out,m,t,d,v=.2,p=.05){const f=mtof(m),k=K(c),o=c.createOscillator(),g=c.createGain(),end=t+d+.4;o.setPeriodicWave(k.flute);o.frequency.value=f;
    vib(c,o.frequency,t,5.1,f*.0055,Math.min(.5,d*.55),end);env(g.gain,t,d,.085,v,.22);const P=pan(c,out,p);o.connect(lp(c,3800)).connect(g).connect(P);o.start(t);o.stop(end);
    const n=c.createBufferSource();n.buffer=k.noise;n.loop=true;const bp=c.createBiquadFilter();bp.type='bandpass';bp.frequency.value=Math.min(9000,f*2.2);bp.Q.value=1.4;
    const ng=c.createGain();ng.gain.setValueAtTime(0,t);ng.gain.linearRampToValueAtTime(v*.32,t+.03);ng.gain.exponentialRampToValueAtTime(v*.05,t+.22);ng.gain.linearRampToValueAtTime(0,t+d+.15);
    n.connect(bp).connect(ng).connect(P);n.start(t,Math.random());n.stop(end)},
  clar(c,out,m,t,d,v=.1,p=-.3){const f=mtof(m),o=c.createOscillator(),g=c.createGain(),end=t+d+.4;o.setPeriodicWave(K(c).clar);o.frequency.value=f;
    vib(c,o.frequency,t,4.6,f*.003,.4,end);env(g.gain,t,d,.07,v,.2);o.connect(lp(c,2200)).connect(g).connect(pan(c,out,p));o.start(t);o.stop(end)},
  strings(c,out,ms,t,d,v=.035,p=0,cut=1900){const g=c.createGain(),f=lp(c,cut,.3),hs=c.createBiquadFilter(),end=t+d+.8;hs.type='highshelf';hs.frequency.value=2500;hs.gain.value=-10;
    env(g.gain,t,d,Math.min(.45,d*.35),v,.6);const l=c.createOscillator(),lg=c.createGain();l.frequency.value=5.4;lg.gain.value=7;l.connect(lg);l.start(t);l.stop(end);
    for(const m of ms)for(const dt of [-9,-2,7]){const o=c.createOscillator();o.type='sawtooth';o.frequency.value=mtof(m);o.detune.value=dt+Math.random()*3;lg.connect(o.detune);o.connect(f);o.start(t);o.stop(end)}
    f.connect(hs).connect(g).connect(pan(c,out,p))},
  bass(c,out,m,t,d,v=.07){I.strings(c,out,[m,m-12],t,d,v,.15,650)},
  horn(c,out,ms,t,d,v=.03,p=.35){const g=c.createGain(),f=lp(c,700,.8),end=t+d+.8;env(g.gain,t,d,.35,v,.5);
    for(const m of ms)for(const dt of [-4,4]){const o=c.createOscillator();o.type='sawtooth';o.frequency.value=mtof(m);o.detune.value=dt;o.connect(f);o.start(t);o.stop(end)}
    f.connect(g).connect(pan(c,out,p))},
  pizz(c,out,m,t,v=.16,p=-.15){const o=c.createOscillator(),g=c.createGain();o.type='triangle';o.frequency.value=mtof(m);
    g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+.004);g.gain.exponentialRampToValueAtTime(.0005,t+.45);o.connect(lp(c,1400)).connect(g).connect(pan(c,out,p));o.start(t);o.stop(t+.5)},
  harp(c,out,m,t,v=.09,p=-.4){const f=mtof(m),g=c.createGain();g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+.005);g.gain.exponentialRampToValueAtTime(.0004,t+2.2);
    const F=lp(c,3200);F.connect(g).connect(pan(c,out,p));for(const [k,a,ty] of [[1,1,'sine'],[1,.35,'triangle'],[2,.12,'sine']]){const o=c.createOscillator(),og=c.createGain();o.type=ty;o.frequency.value=f*k;og.gain.value=a;o.connect(og).connect(F);o.start(t);o.stop(t+2.3)}},
  celesta(c,out,m,t,v=.07,p=.45){const f=mtof(m),P=pan(c,out,p);for(const [k,a,dc] of [[1,1,1.5],[4,.22,.5],[10,.05,.2]]){const o=c.createOscillator(),g=c.createGain();o.frequency.value=f*k;
    g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v*a,t+.003);g.gain.exponentialRampToValueAtTime(.0004,t+dc);o.connect(g).connect(P);o.start(t);o.stop(t+dc+.05)}},
  timp(c,out,m,t,v=.22){const f=mtof(m),o=c.createOscillator(),g=c.createGain();o.frequency.setValueAtTime(f*1.03,t);o.frequency.exponentialRampToValueAtTime(f,t+.2);
    g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+.01);g.gain.exponentialRampToValueAtTime(.0005,t+1.8);o.connect(g).connect(out);o.start(t);o.stop(t+1.9);
    const n=c.createBufferSource();n.buffer=K(c).noise;const ng=c.createGain(),F=lp(c,300);ng.gain.setValueAtTime(v*.5,t);ng.gain.exponentialRampToValueAtTime(.001,t+.25);n.connect(F).connect(ng).connect(out);n.start(t);n.stop(t+.3)},
};
/* --- ホール残響と全体 --- */
function hall(c,dest,wet=.32){const L=Math.floor(c.sampleRate*3.4),b=c.createBuffer(2,L,c.sampleRate);
  for(let ch=0;ch<2;ch++){const d=b.getChannelData(ch);let y=0;for(let i=0;i<L;i++){const x=(Math.random()*2-1)*Math.pow(1-i/L,4)*(i<c.sampleRate*.012?0:1);y+=(x-y)*.35;d[i]=y}}
  const cv=c.createConvolver();cv.buffer=b;const comp=c.createDynamicsCompressor();comp.threshold.value=-16;comp.ratio.value=3;comp.attack.value=.02;comp.release.value=.3;
  const dry=c.createGain(),wg=c.createGain(),bus=c.createGain();dry.gain.value=1;wg.gain.value=wet*2.2;bus.connect(dry).connect(comp);bus.connect(cv);cv.connect(wg).connect(comp);comp.connect(dest);return bus}
/* --- 曲 --- */
const seq=(c,out,arr,t0,spb,fn)=>{let t=t0;for(const [m,b] of arr){if(m!=null)fn(c,out,m,t,b*spb);t+=b*spb}};
const PIECES={
  /* A「朝の庭」ニ長調 4/4・80BPM：フルートが歌い、ハープが分散和音、後半にクラリネットとホルン */
  A:{title:'朝の庭',bpm:80,beats:20,play(c,out,t0){const s=60/80,
      CH=[[62,66,69],[61,64,69],[62,66,71],[61,66,69],[62,67,71],[62,66,69],[62,67,71],[61,64,69]],BS=[50,49,47,45,43,42,43,45];
      CH.forEach((ch,i)=>{const t=t0+i*2*s;I.strings(c,out,ch,t,2*s,.03,-.1);I.bass(c,out,BS[i],t,2*s);
        [ch[0]-12,ch[1]-12,ch[2]-12,ch[1]].forEach((m,j)=>I.harp(c,out,m,t+j*s/2,.07));if(i>=4)I.horn(c,out,[ch[0]-12,ch[2]-12],t,2*s,.022)});
      const tE=t0+16*s;I.strings(c,out,[62,66,69,74],tE,4*s,.034);I.bass(c,out,38,tE,4*s,.08);I.horn(c,out,[50,57],tE,4*s,.025);I.timp(c,out,38,tE,.16);
      [62,66,69,74,78].forEach((m,j)=>I.harp(c,out,m,tE+j*.09,.08));[86,90,93].forEach((m,j)=>I.celesta(c,out,m,tE+.4+j*.22));
      seq(c,out,[[78,1],[81,1],[76,1.5],[73,.5],[74,1],[78,1],[73,2],[71,.5],[74,.5],[79,1],[78,1],[74,1],[76,.5],[74,.5],[71,1],[73,1],[76,1],[74,4]],t0,s,(c,o,m,t,d)=>I.flute(c,o,m,t,d*.97));
      seq(c,out,[[null,8],[62,1],[67,1],[66,2],[67,1],[64,1],[64,1],[61,1],[66,4]],t0,s,(c,o,m,t,d)=>I.clar(c,o,m,t,d*.95))}},
  /* B「ワルツの小道」ト長調 3/4・96BPM：ピチカートの伴奏にフルートとクラリネットの二重奏 */
  B:{title:'ワルツの小道',bpm:96,beats:27,play(c,out,t0){const s=60/96,
      CH=[[59,62,67],[57,62,66],[59,64,67],[59,62,66],[60,64,67],[59,62,67],[60,64,67],[57,62,66]],BS=[43,42,40,38,36,35,36,38];
      CH.forEach((ch,i)=>{const t=t0+i*3*s;I.pizz(c,out,BS[i],t,.22,0);I.pizz(c,out,BS[i]-12,t,.12,0);for(const k of [1,2])ch.forEach(m=>I.pizz(c,out,m,t+k*s,.07,-.25));
        I.strings(c,out,ch.map(m=>m+12),t,3*s,.016,.2,1600);if(i%2==1)I.harp(c,out,ch[2]+12,t+2.5*s,.05)});
      const tE=t0+24*s;I.strings(c,out,[55,59,62,67],tE,3*s,.03);I.bass(c,out,43,tE,3*s,.07);I.timp(c,out,43,tE,.12);[79,83,86,91].forEach((m,j)=>I.celesta(c,out,m,tE+.2+j*.15,.06));
      seq(c,out,[[74,2],[79,1],[78,1.5],[76,.5],[74,1],[76,2],[71,1],[74,3],[72,1],[76,1],[79,1],[74,1.5],[71,.5],[74,1],[76,1],[72,1],[69,1],[78,2],[81,1],[79,3]],t0,s,(c,o,m,t,d)=>I.flute(c,o,m,t,d*.92,.19));
      seq(c,out,[[null,12],[64,1],[67,1],[72,1],[71,1.5],[67,.5],[71,1],[72,1],[69,1],[64,1],[74,2],[78,1],[71,3]],t0,s,(c,o,m,t,d)=>I.clar(c,o,m,t,d*.9,.09))}},
  /* C「星の宝物庫」ヘ長調 4/4・66BPM：ハープの流れる分散和音、ホルンの和音、フルートの長い旋律とチェレスタのきらめき */
  C:{title:'星の宝物庫',bpm:66,beats:20,play(c,out,t0){const s=60/66,
      CH=[[65,69,72],[64,67,72],[65,69,74],[64,69,72],[65,70,74],[65,69,72],[65,70,74],[64,67,72]],BS=[41,40,38,36,34,33,34,36];
      I.timp(c,out,41,t0,.12);
      CH.forEach((ch,i)=>{const t=t0+i*2*s;I.horn(c,out,ch.map(m=>m-12),t,2*s,.026,-.2);I.bass(c,out,BS[i],t,2*s,.06);I.strings(c,out,ch,t,2*s,.018,.25,1500);
        [BS[i]+12,ch[0]-12,ch[1]-12,ch[2]-12,ch[0],ch[1],ch[2],ch[1]].forEach((m,j)=>I.harp(c,out,m,t+j*s/4,.065,-.35));
        if(i%2==0)I.celesta(c,out,ch[2]+24,t+1.5*s,.05);});
      const tE=t0+16*s;I.strings(c,out,[53,60,65,69],tE,4*s,.03);I.bass(c,out,29+12,tE,4*s,.08);I.horn(c,out,[53,60],tE,4*s,.03);I.timp(c,out,41,tE,.15);
      [65,69,72,77,81,84].forEach((m,j)=>I.harp(c,out,m,tE+j*.08,.07));[89,93,96].forEach((m,j)=>I.celesta(c,out,m,tE+.6+j*.25,.06));
      seq(c,out,[[72,2],[79,1],[76,1],[77,1.5],[74,.5],[76,2],[74,1],[77,1],[81,1],[79,.5],[77,.5],[74,1],[79,1],[76,1],[79,1],[77,4]],t0,s,(c,o,m,t,d)=>I.flute(c,o,m,t,d*.97,.2))}},
};
/* ===== 本編「星の宝物庫」（ヘ長調・66BPM・約80秒でループ） =====
   A1 主題 → A2 主題の変奏＋クラリネット → B 短調の中間部 → A3 全合奏 → A4 静かな再現 → 終わりの句（属和音で A1 へ戻る） */
const BPM=66,SB=60/BPM;
const CA=[[65,69,72],[64,67,72],[65,69,74],[64,69,72],[65,70,74],[65,69,72],[65,70,74],[64,67,72]],BA=[41,40,38,36,34,33,34,36];
const CB=[[62,65,69],[60,64,69],[62,65,70],[60,65,69],[62,67,70],[62,65,69],[62,65,70],[60,64,67]],BB=[38,36,34,33,43,41,34,36];
const TH=[[72,2],[79,1],[76,1],[77,1.5],[74,.5],[76,2],[74,1],[77,1],[81,1],[79,.5],[77,.5],[74,1],[79,1],[76,1],[79,1]];
const TV=[[77,1],[81,1],[84,1.5],[79,.5],[81,1],[77,1],[76,1.5],[72,.5],[74,.5],[77,.5],[82,1],[81,1],[77,1],[79,.5],[77,.5],[74,1],[76,1],[79,1]];
const fl=(v=.2)=>(c,o,m,t,d)=>I.flute(c,o,m,t,d*.97,v), cl=(v=.09)=>(c,o,m,t,d)=>I.clar(c,o,m,t,d*.95,v);
function accomp(c,out,t0,CH,BS,o){CH.forEach((ch,i)=>{const t=t0+i*2*SB;
  if(o.horn)I.horn(c,out,ch.map(m=>m-12),t,2*SB,o.horn,-.2);I.bass(c,out,BS[i],t,2*SB,o.bass||.06);
  if(o.pad)I.strings(c,out,ch,t,2*SB,o.pad,.25,1500);if(o.vln)I.strings(c,out,ch.map(m=>m+12),t,2*SB,o.vln,-.25,1700);
  if(o.harp)[BS[i]+12,ch[0]-12,ch[1]-12,ch[2]-12,ch[0],ch[1],ch[2],ch[1]].forEach((m,j)=>I.harp(c,out,m,t+j*SB/4,o.harp,-.35));
  if(o.pizz){I.pizz(c,out,BS[i],t,.16,0);I.pizz(c,out,ch[1]-12,t+SB,.08,-.2)}
  if(o.cel&&i%2==0)I.celesta(c,out,ch[2]+24,t+1.5*SB,o.cel);if(o.timp&&i%4==0)I.timp(c,out,BS[i]<38?BS[i]+12:BS[i],t,o.timp)})}
const SECTIONS=[
  {name:'A1',beats:16,play(c,out,t){accomp(c,out,t,CA,BA,{horn:.022,pad:.014,harp:.06,cel:.045,timp:.1});seq(c,out,TH,t,SB,fl(.19))}},
  {name:'A2',beats:16,play(c,out,t){accomp(c,out,t,CA,BA,{horn:.02,pad:.02,harp:.055,cel:.04});seq(c,out,TV,t,SB,fl(.2));
    seq(c,out,[[65,2],[67,2],[69,2],[69,2],[70,2],[69,2],[65,2],[64,2]],t,SB,cl(.075))}},
  {name:'B',beats:16,play(c,out,t){accomp(c,out,t,CB,BB,{pad:.022,pizz:1,harp:.04,bass:.05});
    seq(c,out,[[69,1.5],[70,.5],[72,2],[74,1],[72,.5],[70,.5],[69,2],[70,2],[69,2],[70,2],[67,2]],t,SB,cl(.1));
    seq(c,out,[[null,8],[79,1.5],[77,.5],[77,1],[74,1],[77,.5],[79,.5],[82,1],[79,2]],t,SB,fl(.19));
    [[2,86],[6,84],[10,86],[14,84]].forEach(([b,m])=>I.celesta(c,out,m,t+b*SB,.035))}},
  {name:'A3',beats:16,play(c,out,t){accomp(c,out,t,CA,BA,{horn:.032,pad:.024,vln:.012,harp:.06,timp:.14,bass:.075});seq(c,out,TH,t,SB,fl(.22));
    seq(c,out,TH.map(([m,d])=>[m-12,d]),t,SB,(c,o,m,tt,d)=>I.strings(c,o,[m],tt,d*.98,.03,-.3,2200));
    seq(c,out,[[65,2],[67,2],[69,2],[69,2],[70,2],[69,2],[70,2],[67,2]],t,SB,cl(.07))}},
  {name:'A4',beats:16,play(c,out,t){accomp(c,out,t,CA,BA,{pad:.012,harp:.05,cel:.05,bass:.045});seq(c,out,TH.map(([m,d])=>[m-12,d]),t,SB,fl(.21))}},
  {name:'K',beats:8,play(c,out,t){const ch=[[65,70,74],[62,67,70],[64,67,72],[64,67,72]],bs=[34,43,36,36];
    ch.forEach((x,i)=>{if(i===3)return;const d=(i===2?4:2)*SB,tt=t+i*2*SB;I.strings(c,out,x,tt,d,.022,.25,1500);I.bass(c,out,bs[i],tt,d,.06);I.horn(c,out,x.map(m=>m-12),tt,d,.022,-.2)});
    [60,64,67,72,76,79,84,88].forEach((m,j)=>I.harp(c,out,m,t+4*SB+j*.11,.06,-.3));
    seq(c,out,[[74,1],[77,1],[79,1],[74,1],[76,2],[79,2]],t,SB,fl(.18))}},
];
const ENDING={beats:6,play(c,out,t){I.strings(c,out,[53,60,65,69],t,5*SB,.028);I.bass(c,out,41,t,5*SB,.08);I.horn(c,out,[53,60],t,5*SB,.028);I.timp(c,out,41,t,.15);
  [65,69,72,77,81,84].forEach((m,j)=>I.harp(c,out,m,t+j*.08,.07));[89,93,96].forEach((m,j)=>I.celesta(c,out,m,t+.6+j*.25,.05));I.flute(c,out,77,t,4*SB,.18)}};
PIECES.full={title:'星の宝物庫（本編）',bpm:BPM,beats:SECTIONS.reduce((a,x)=>a+x.beats,0)+ENDING.beats,play(c,out,t0){let t=t0;for(const x of SECTIONS){x.play(c,out,t);t+=x.beats*SB}ENDING.play(c,out,t)}};
return {I,hall,PIECES,SECTIONS,SB}})();
