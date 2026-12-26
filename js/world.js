/* The endless row. Rooms are numbered along it (…, -1, 0, 1, 2, …) and each number is given one of the ten rooms the first time anyone could see it.
   They follow in order; past the last room, or back past the first, comes the first or the second, by chance. There is no way out. */
const World = (() => {
const L=11,WATER=-1.66;
function make(N,start=0,chance=Math.random){
  let at=new Map([[0,start]]),lo=0,hi=0,base=0;const either=()=>chance()<.5?0:1;
  const W={L,N,rounds:0,
    of(n){while(hi<n){const b=at.get(hi);at.set(++hi,b<N-1?b+1:either())}while(lo>n){const b=at.get(lo);at.set(--lo,b>0?b-1:either())}return at.get(n)},
    slot:z=>Math.floor(z/L),
    // the closest place along the row that holds room b, no further than `far` rooms away
    find(b,n,far=1){for(let d=0;d<=far;d++)for(const s of d?[1,-1]:[1])if(W.of(n+d*s)===b)return n+d*s;return null},
    // start again somewhere else on the row, in room b
    jump(b){base=hi+40;at=new Map([[base,b]]);lo=hi=base;return base},
    // forget what is far behind, so a long walk costs nothing
    trim(n,keep=24){while(lo<n-keep)at.delete(lo++);while(hi>n+keep)at.delete(hi--)},
    get size(){return at.size}};
  return W}
return{make,L,WATER}})();
if(typeof module!=='undefined')module.exports=World;
