// Ballprüfung: findet Pässe, die starten, bevor der vorige Ball angekommen ist (Ball springt), oder die ohne Spieler am Ball starten.
// Aufruf: node ballpruefung.mjs einheiten.json (Liste oder eine Einheit). Nachbau von buildPlay für pass, lauf, dribbling, blick, ruf;
// Tafeln mit option, dreh, spitzeln oder abnehmen werden übersprungen. Entstanden 26.12.2026 an UE-237.
import fs from "node:fs";
const e=JSON.parse(fs.readFileSync(process.argv[2]));const alle=Array.isArray(e)?e:[e];
const cl=(v,a,b)=>Math.max(a,Math.min(b,v)),D=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const ahead=(f,t)=>{const d=D(f,t)||1,ux=(t[0]-f[0])/d,uy=(t[1]-f[1])/d;return[t[0]+ux*2.2,t[1]+Math.max(uy*2.2,0)+1.5]};
const ctl=(a,b,n=0)=>{const dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy)||1;return[(a[0]+b[0])/2-dy/l*n,(a[1]+b[1])/2+dx/l*n]};
export function play(b){const pos={},tr={};let t=.5;(b.players||[]).forEach((p,i)=>pos[p.id||"p"+(i+1)]=[p.x,p.y]);const balls=(b.balls||[]).map((p,i)=>{const k=p.id||"b"+(i+1);pos[k]=[p.x,p.y];return k});
for(const k in pos)tr[k]={start:pos[k],segs:[]};const st=[];
for(const s of b.steps||[]){const t0=t;let end=t0,pe=t0;for(const m of s.moves||[]){const a=(m.after?pe:t0)+(m.delay||0);
if(m.type==="ruf"){pe=a+.4;end=Math.max(end,a+.9);continue}
if(m.type==="blick"){const z=a+(m.dauer||(m.von?.length===2?1.7:.9));pe=z;end=Math.max(end,z);continue}
if(["option","dreh","spitzeln","abnehmen"].includes(m.type))return null;
const f=m.from?.length===2?m.from:pos[m.who];if(!f||!m.to)continue;const d=D(f,m.to),ty=m.type||(balls.includes(m.who)?"pass":"lauf");
const z=a+(ty==="pass"?cl(.3+d*.014,.4,1.1):cl(.45+d*.035,.7,2.4));
if(tr[m.who]){tr[m.who].segs.push({t0:a,t1:z,from:f,to:m.to,c:ctl(f,m.to,m.bend||0),p:ty==="pass"});pos[m.who]=m.to}
if(m.ball&&tr[m.ball]){const bf=pos[m.ball],bt=ahead(f,m.to);tr[m.ball].segs.push({t0:a,t1:z,from:bf,to:bt,c:ctl(bf,bt,m.bend||0)});pos[m.ball]=bt}
pe=z;end=Math.max(end,z)}if(end===t0)end=t0+.8;st.push([t0,end]);t=end+.45}return{tr,st,balls,total:t}}
export function at(k,t){let g;for(const s of k.segs){if(s.t0<=t)g=s;else break}if(!g)return k.start;if(t>=g.t1)return g.to;let p=(t-g.t0)/(g.t1-g.t0);p=g.p?1-(1-p)**2:p*p*(3-2*p);const q=1-p;return[0,1].map(i=>q*q*g.from[i]+2*q*p*g.c[i]+p*p*g.to[i])}
const mg=(a,b)=>{const m={...a};for(const[k,v]of Object.entries(b||{}))if(Array.isArray(v)?v.length:v!=null)m[k]=v;return m};
const out={};
for(const u of alle){if(!u.board||u.kind==="Taktik")continue;[["Grundform",u.board],...(u.versions||[]).map(v=>[v.label,mg(u.board,v.board)])].forEach(([lab,b])=>{const P=play(b);if(!P)return;const pl=(b.players||[]).filter(p=>p.team).map((p,i)=>p.id||"p"+(i+1));
P.balls.forEach(k=>{const g=P.tr[k].segs;g.forEach((s,i)=>{const n=P.st.findIndex(x=>s.t0<=x[1]+.01)+1;
 if(i&&s.t0<g[i-1].t1-.05)(out[u.code]??=[]).push(`${lab} ${n}: Ball ${k} startet ${(g[i-1].t1-s.t0).toFixed(2)} s zu früh (überholt sich)`);
 if(s.p){const w=pl.map(q=>[D(at(P.tr[q],s.t0),s.from),q]).sort((a,b)=>a[0]-b[0])[0];if(w&&w[0]>4)(out[u.code]??=[]).push(`${lab} ${n}: Pass ${k} startet ohne Spieler am Ball (nächster ${w[1]} ${w[0].toFixed(1)})`);
 const z=pl.map(q=>[D(at(P.tr[q],s.t1),s.to),q]).sort((a,b)=>a[0]-b[0])[0];if(alle.length===1&&z[0]>4)(out[u.code]??=[]).push(`${lab} ${n}: Pass kommt bei niemandem an (${z[1]} ${z[0].toFixed(1)})`)}})})})}
console.log(Object.keys(out).length,"Einheiten mit Funden");for(const[k,v]of Object.entries(out))console.log(k,(alle.find(x=>x.code===k)||{}).title,"|",v.join(" ; "));
