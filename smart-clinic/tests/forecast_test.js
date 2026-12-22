// Smart Clinic forecast tests: re-runs the prototype demand generator, forecast and 28-day alert rule.
// Run: node tests/forecast_test.js
// Re-runs the prototype's own demand generator, forecast and alert rule
const M0=[['tld',95,55,.004],['met',120,41,.006],['aml',210,62,.005],['ins',38,9,.003],['hct',340,48,.002],['sim',260,22,.004],['ena',400,30,.001]];
const wma=a=>{const s=a.slice(-6);let t=0,w=0;s.forEach((v,i)=>{t+=v*(i+1);w+=i+1});return t/w};
const mk=seed=>()=>(seed=seed*16807%2147483647)/2147483647;
// A: the prototype's three sample clinics, last 4 of 12 weeks held out
let ae=0,act=0,nae=0,ape=[];
for(const [nm,seed,b] of [['Community',7,1],['City',31,1.8],['District Hospital',55,3.2]]){
 const r=mk(seed);let A=0,S=0,N=0,P=[];
 for(const [id,st,base0,tr] of M0){const base=Math.round(base0*b);
  const h=[...Array(12)].map((_,i)=>Math.round(base*(1+tr*i)*(1+.07*Math.sin(i*1.3))*(.92+.16*r())));[...Array(4)].forEach(()=>r());
  const p=wma(h.slice(0,8)),n=h[7];h.slice(8).forEach(a=>{A+=Math.abs(a-p);N+=Math.abs(a-n);S+=a;P.push(Math.abs(a-p)/a)})}
 console.log(nm,'MAE',(A/28).toFixed(2),'WAPE',(100*A/S).toFixed(1),'naive',(100*N/S).toFixed(1),'MAPE',(100*P.reduce((x,y)=>x+y)/28).toFixed(1));ae+=A;act+=S;nae+=N;ape.push(...P)}
console.log('ALL MAE',(ae/84).toFixed(2),'WAPE',(100*ae/act).toFixed(1),'naive',(100*nae/act).toFixed(1),'MAPE',(100*ape.reduce((x,y)=>x+y)/84).toFixed(1));
// B: warning lead time. Daily stock check, 28-day rule, no reorder; run to stock-out.
function lead(surge,runs=1000){const L=[];const r=mk(2026);
 for(let k=0;k<runs;k++)for(const [id,st,base,tr] of M0){
  const D=i=>base*(1+tr*i)*(1+.07*Math.sin(i*1.3))*(.92+.16*r());
  const h=[...Array(12)].map((_,i)=>Math.round(D(i)));let stock=base*(7+3*r()),flag=null,day=0;
  const sw=12+Math.floor(r()*8);
  for(let w=12;w<40;w++){const bk=Math.round(base*(1+tr*w)*(.96+.08*r()));const fc=Math.round(.5*wma(h)+.5*bk);
   const d=Math.round(D(w)*(surge&&w>=sw?1+surge:1));let out=false;
   for(let x=0;x<7;x++){if(flag===null&&stock/(fc/7)<28)flag=day;stock-=d/7;day++;if(stock<=0){out=true;break}}
   h.push(d);if(out)break}
  L.push(day-flag)}
 L.sort((a,b)=>a-b);const q=p=>L[Math.floor(p*(L.length-1))];
 console.log('surge',surge,'n',L.length,'median',q(.5),'p5',q(.05),'min',L[0],'max',L[L.length-1],'share14-28+',(100*L.filter(x=>x>=14).length/L.length).toFixed(1),'>=21',(100*L.filter(x=>x>=21).length/L.length).toFixed(1))}
lead(0);lead(.3);lead(.5);
