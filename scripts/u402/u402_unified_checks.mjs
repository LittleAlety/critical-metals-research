// U402 M1 synthetic checks, not experimental validation.
function checks(){
 const R=.008314462618,T=298.15,RT=R*T,out=[];
 const check=(id,label,actual,expected,tol=1e-10)=>{const ok=typeof expected==="number"?Number.isFinite(actual)&&Math.abs(actual-expected)<=tol*Math.max(1,Math.abs(expected)):actual===expected;if(!ok)throw Error(id+": "+JSON.stringify({actual,expected}));out.push({id,label,actual,expected,tolerance:typeof expected==="number"?tol:null,status:"PASS"});};
 const parts=(f,B,Q)=>[-RT*Math.log(f),-RT*Math.log(B),-RT*Math.log(Q/B)];
 const sum=x=>x.reduce((a,b)=>a+b,0),g=(A,B)=>-RT*Math.log(A/B),D=(r)=>r.f*r.Q;
 const A={f:.3,B:5,Q:40},B={f:.6,B:2,Q:5};
 const pa=parts(A.f,A.B,A.Q),pb=parts(B.f,B.B,B.Q),d=pa.map((v,i)=>v-pb[i]);
 check("M1-C01","three-part cycle closure",sum(d),g(D(A),D(B)));
 check("M1-C02","sign convention A favored",g(D(A),D(B))<0,true);
 check("M1-C03","A/B swap antisymmetry",g(D(A),D(B))+g(D(B),D(A)),0);
 check("M1-C04","virtual intermediate gauge invariance",sum(parts(A.f,A.B*Math.exp(1.7),A.Q))-sum(parts(B.f,B.B*Math.exp(-.8),B.Q)),sum(d));
 check("M1-C05","common multiplicative D offset cancellation",g(7*D(A),7*D(B)),g(D(A),D(B)));
 const interval=(a)=>[sum(a.map(x=>x[0])),sum(a.map(x=>x[1]))],eps=RT*Math.log(1.1);
 const classify=(I)=>I[1]<-eps?"A":I[0]>eps?"B":"AMBIGUOUS";
 check("M1-C06","dominant contribution with conservative bound",classify(interval([[-1,-.8],[-5,-4],[.2,2]])),"A");
 check("M1-C07","missing margin forces abstention",classify(interval([[-1,-.8],[-2,1],[0,2]])),"AMBIGUOUS");
 const ref=2.1,dr=.7,x0=-2,xstar=x0+ref/(RT*dr),G=x=>ref-RT*dr*(x-x0);
 check("M1-C08","analytic local reversal root",G(xstar),0);
 check("M1-C09","continuous opposite endpoint signs",G(xstar-.8)*G(xstar+.8)<0,true);
 const rootShift=.21/(RT*dr);
 check("M1-C10","bounded additive energy error moves root by at most E/m",Math.abs((x0+(ref+.21)/(RT*dr))-xstar),rootShift);
 const terms=[{k:1.2,n:1},{k:.45,n:3},{k:.09,n:4}],x=-.4,h=1e-5;
 const weights=x=>terms.map(t=>t.k*Math.exp(t.n*x)),logZ=x=>Math.log(sum(weights(x))),w=weights(x),mu=sum(w.map((v,i)=>v*terms[i].n))/sum(w),variance=sum(w.map((v,i)=>v*(terms[i].n-mu)**2))/sum(w);
 check("M1-C11","log-partition derivative = occupancy mean",(logZ(x+h)-logZ(x-h))/(2*h),mu,1e-8);
 const means=x=>{const w=weights(x);return sum(w.map((v,i)=>v*terms[i].n))/sum(w);};
 check("M1-C12","log-partition curvature = occupancy variance",(means(x+h)-means(x-h))/(2*h),variance,1e-8);
 check("M1-C13","preorganization 1% reference energy",-RT*Math.log(.01),11.416019004860116,1e-6);
 const phi=1.5,ea=4*phi/(1+4*phi),eb=phi/(1+phi),dtime=(e,tau,t)=>{const et=e*(-Math.expm1(-t/tau));return et/(phi*(1-et));},alpha=t=>dtime(ea,10,t)/dtime(eb,1,t);
 check("M1-C14","finite-time kinetic inversion despite equilibrium A selectivity",alpha(.001)<1&&alpha(1000)>1,true);
 check("M1-C15","equilibrium limit recovers alpha",alpha(1000),4);
 check("M1-C16","early time alpha limit",alpha(1e-7),(ea/10)/eb,1e-7);
 const alphaEqual=t=>dtime(ea,2,t)/dtime(eb,2,t);
 check("M1-C17","equal relaxation times preserve direction but not magnitude",alphaEqual(.5)>1&&Math.abs(alphaEqual(.5)-4)>.1,true);
 check("M1-C18","selectivity alone does not identify single metal recovery",Math.abs(phi*4/(1+phi*4)-phi*40/(1+phi*40))>.1&&g(4,1)===g(40,10),true);
 return {classification:"SYNTHETIC_FORMULA_CHECKS_ONLY",temperature_K:T,checks:out,passed:out.length,failed:0,notes:"No experimental data or fitted constants; checks do not establish novelty, empirical prediction or identifiable decomposition."};
}
console.log(JSON.stringify(checks(),null,2));
