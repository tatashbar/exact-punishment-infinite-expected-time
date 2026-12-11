// Separate elementary Catalan/ballot check for the native complementary-cap chart.
const gcd=(a,b)=>b?gcd(b,a%b):a<0n?-a:a;
const Q=(a,b=1n)=>{a=BigInt(a);b=BigInt(b);const d=gcd(a,b);return[a/d,b/d];};
const add=(x,y)=>Q(x[0]*y[1]+y[0]*x[1],x[1]*y[1]);
const sub=(x,y)=>Q(x[0]*y[1]-y[0]*x[1],x[1]*y[1]);
const mul=(x,y)=>Q(x[0]*y[0],x[1]*y[1]);
const eq=(x,y)=>x[0]===y[0]&&x[1]===y[1];
const le=(x,y)=>x[0]*y[1]<=y[0]*x[1];
const pw=(x,n)=>Q(x[0]**BigInt(n),x[1]**BigInt(n));
const bin=(n,k)=>{let s=1n;for(let i=1;i<=k;i++)s=s*BigInt(n+1-i)/BigInt(i);return s;};
const z=Q(0), one=Q(1), up=[Q(1,2),Q(3,5),Q(3,20),Q(3,10)], down=[Q(1,2),Q(3,20),Q(3,5),Q(3,10)];
const targets=[Q(1),Q(2,3),Q(1,6),Q(1,3)];
let partial=[z,z,z,z], timeHits=z, tTailSum=z, checks=0;
for(let k=0;k<=64;k++){
 const cat=bin(2*k,k)/BigInt(k+1), t=2*k+1;
 const hit=up.map((a,i)=>mul(Q(cat),mul(pw(a,k+1),pw(down[i],k))));
 if(!eq(hit[1],mul(Q(4),hit[2]))||!eq(hit[3],mul(Q(2),hit[2])))throw Error("same true score ratio");
 for(let i=0;i<4;i++){
  partial[i]=add(partial[i],hit[i]);
  const delta=sub(targets[i],partial[i]);
  if(!le(z,delta)||!le(delta,pw(add(up[i],down[i]),t)))throw Error("finite true hitting approximation");
  checks++;
 }
 const fairTail=Q(bin(t,Math.floor(t/2)),2n**BigInt(t));
 if(!eq(add(partial[0],fairTail),one))throw Error("fair reflection");
 timeHits=add(timeHits,mul(Q(t),hit[0]));
 if(k===0)tTailSum=one; else{
  for(const d of [t-2,t-1])tTailSum=add(tTailSum,Q(bin(d,Math.floor(d/2)),2n**BigInt(d)));
 }
 if(!eq(add(timeHits,mul(Q(t),fairTail)),tTailSum))throw Error("actual acquisition time expectation");
}
for(let i=0;i<4;i++)if(!eq(targets[i],add(up[i],mul(down[i],mul(targets[i],targets[i])))))throw Error("rational first-passage root");
console.log(JSON.stringify({rationalTargets:targets.map(x=>x.join("/")),trueFirstHitLengths:"1,3,...,129",nativeModeMassChecks:checks,result:"PASS"}));
