// Exact arithmetic for the actual finite balanced-cap chart. No floating-point arithmetic.
const gcd=(a,b)=>b?gcd(b,a%b):a<0n?-a:a;
const R=(a,b=1n)=>{a=BigInt(a);b=BigInt(b);if(!b)throw Error("zero denominator");if(b<0n){a=-a;b=-b;}const d=gcd(a,b);return[a/d,b/d];};
const add=(x,y)=>R(x[0]*y[1]+y[0]*x[1],x[1]*y[1]), neg=x=>R(-x[0],x[1]),sub=(x,y)=>add(x,neg(y)),mul=(x,y)=>R(x[0]*y[0],x[1]*y[1]),eq=(x,y)=>x[0]===y[0]&&x[1]===y[1],le=(x,y)=>x[0]*y[1]<=y[0]*x[1],show=x=>x.join("/");
const z=R(0),one=R(1),two=R(2),four=R(4);
const chart = require("./game.json");
const parse = s => R(...s.split("/"));
const rows = chart.testerModes.map(i => ["U","D","Kill"].map(j => parse(chart.monitorRows[i][j])));
const targets = chart.testerModes.map(i => parse(chart.targetVoluntary[i]));
function power(x,n){let y=one;for(let j=0;j<n;j++)y=mul(x,y);return y;}
function pow2(n){return n>=0?R(2n**BigInt(n)):R(1n,2n**BigInt(-n));}
for(let i=0;i<4;i++){
 const [a,b,k]=rows[i],u=targets[i];
 if(!eq(add(add(a,b),k),one)||!eq(u,add(a,mul(b,mul(u,u)))))throw Error("native row/first passage");
 // For killed modes the second root of b r²-r+a is a/(bu)>1.
 if(i>0 && le(a,mul(b,u)))throw Error("wrong first passage branch");
 if(i===0&&!eq(u,one))throw Error("fair recurrence");
}
for(const k of [0,1])if(!eq(mul(rows[3][k],rows[3][k]),mul(rows[1][k],rows[2][k])))throw Error("geometric likelihood rows");
if(!eq(add(targets[1],mul(four,targets[2])),mul(four,targets[3])))throw Error("nonzero target defect");
for(let s=-100;s<=100;s++){
 const d=sub(add(pow2(s),mul(four,pow2(-s))),four);
 if(s===1?!eq(d,z):!le(one,d))throw Error("off-level relative defect");
}
let checks=0;
for(let H=0;H<=72;H++){
 let cur=new Map([[0,[one,one,one,one]]]), V=[z,z,z,z],K=[z,z,z,z],timeF=z,defect=z;
 for(let t=0;t<=H;t++){
  const nxt=new Map();
  for(const [s,mass] of cur){
   if(s===1||t===H){
    for(let i=0;i<4;i++) V[i]=add(V[i],mass[i]);
    timeF=add(timeF,mul(R(t),mass[0]));
    if(!eq(mass[1],mul(pow2(2*s),mass[2]))||!eq(mul(mass[3],mass[3]),mul(mass[1],mass[2])))throw Error("actual stopped likelihood");
    defect=add(defect,mul(mass[3],sub(add(pow2(s),mul(four,pow2(-s))),four)));
    checks++;
   }else{
    for(let i=0;i<4;i++)K[i]=add(K[i],mul(mass[i],rows[i][2]));
    for(let j=0;j<2;j++){
     const d=s+(j===0?1:-1), dst=nxt.get(d)||[z,z,z,z];
     for(let i=0;i<4;i++) dst[i]=add(dst[i],mul(mass[i],rows[i][j]));
     nxt.set(d,dst);
    }
   }
  }
  cur=nxt;
 }
 if(cur.size)throw Error("no true release at deadline");
 for(let i=0;i<4;i++){
  if(!eq(add(V[i],K[i]),one))throw Error("true proper actual mark law");
  const diff=sub(V[i],targets[i]);
  if(!le(z,diff)||!le(diff,power(sub(one,rows[i][2]),H)))throw Error("true deadline coupling");
 }
 if(!eq(defect,sub(add(V[1],mul(four,V[2])),mul(four,V[3]))))throw Error("stopped square total");
 // Reflection check for the fair actual expected acquisition count.
 let reference=z;
 for(let t=0;t<H;t++){
  let bin=1n, k=Math.floor(t/2);
  for(let j=1;j<=k;j++)bin=bin*BigInt(t+1-j)/BigInt(j);
  reference=add(reference,R(bin,2n**BigInt(t)));
 }
 if(!eq(timeF,reference))throw Error("actual fair counted duration vs reflection");
}
console.log(JSON.stringify({targetNativeVoluntaryMasses:targets.map(show),testedDeadlines:"0..72",checkedStoppedAggregates:checks,result:"PASS"}));
