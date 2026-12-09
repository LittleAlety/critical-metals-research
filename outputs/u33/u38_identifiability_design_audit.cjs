#!/usr/bin/env node
'use strict';
// U3.8 synthetic design-rank audit; NOT a fit to experimental data.
const scenarios = {
  single_condition: [[1,0,0,0]],
  ligand_sweep_only: [-2,-1,0,1,2].map(x=>[1,x,0,0]),
  ligand_and_acid_sweeps: [-2,-1,0,1,2].flatMap(x=>[-1,0,1].map(h=>[1,x,h,0])),
  ligand_acid_and_activity_sweeps: [-2,-1,0,1,2].flatMap(x=>[-1,0,1].flatMap(h=>[-1,0,1].map(a=>[1,x,h,a])))
};
function rank(A,tol=1e-10){const m=A.map(r=>r.slice());let row=0,col=0;while(row<m.length&&col<m[0].length){let p=row;for(let i=row+1;i<m.length;i++)if(Math.abs(m[i][col])>Math.abs(m[p][col]))p=i;if(Math.abs(m[p][col])<=tol){col++;continue;}[m[row],m[p]]=[m[p],m[row]];const d=m[row][col];for(let j=col;j<m[0].length;j++)m[row][j]/=d;for(let i=0;i<m.length;i++)if(i!==row){const f=m[i][col];for(let j=col;j<m[0].length;j++)m[i][j]-=f*m[row][j];}row++;col++;}return row;}
const parameters=['logK_ex','p_L','q_H','r_activity'];
const results=Object.entries(scenarios).map(([design,X])=>({design,n:X.length,parameter_count:4,design_rank:rank(X),unidentifiable_dimensions:4-rank(X),parameters}));
console.log(JSON.stringify({model:'log10(D)=log10(Kex)+pL*log10(aL)+qH*log10(aH)+rA*log10(aA)',scope:'synthetic design matrix only',results,warning:'Not experimental evidence. Real extraction requires full species, mass-balance and activity models.'},null,2));