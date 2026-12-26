/* Opens a painting's file: a map that says which numbered slot every pixel belongs to, and the tables that say how each slot changes.
   The map is packed as "same slot as the pixel beside or above me" or "a new one", through a small adaptive binary coder. */
const Slots = (() => {
function map(b,W,H){const M=new Uint16Array(W*H),PF=new Int32Array(3750).fill(32768),PH=new Int32Array(8192).fill(32768),PL=new Int32Array(8704).fill(32768),PT=new Int32Array(8192).fill(32768);
  let up=new Uint8Array(W+2),row=new Uint8Array(W+2),pos=4,code=(b[0]*16777216+(b[1]<<16)+(b[2]<<8)+b[3]),range=4294967295,last=0;
  const bit=(P,i)=>{i*=2;let u=P[i],v=P[i+1];const s=(range>>>16)*(u+v>>1)||1,on=code<s;
    if(on){range=s;u+=65535-u>>4;v+=65535-v>>7}else{code-=s;range-=s;u-=u>>4;v-=v>>7}
    P[i]=u<64?64:u>65472?65472:u;P[i+1]=v<64?64:v>65472?65472:v;
    while(range<16777216){code=code*256+(pos<b.length?b[pos]:0);pos++;range*=256}return on?1:0};
  for(let y=0,n=0;y<H;y++){for(let x=0;x<W;x++,n++){const l=x?M[n-1]:-1,u=y?M[n-W]:-1,d=x&&y?M[n-W-1]:-1,e=y&&x<W-1?M[n-W+1]:-1,c=row[x]*125+up[x+1]*25+up[x+2]*5+(l===u?1:0)+(l===d?2:0);let f=0,a=l;
      if(!bit(PF,c)){if(!bit(PF,625+c)){const t=c%125*3;if(bit(PT,t)){f=1;a=u}else if(bit(PT,t+1)){f=2;a=d}else{f=3;a=e}}
        else{f=4;const q=u>=0?u:l>=0?l:0,p=q+(l>=0?l:q)>>1;let k=0,w=1,t=1;const g=Math.min(15,last)*20;while(bit(PH,g+k))k++;
          for(let i=k-1;i>=0;i--){if(k-1-i<4){const v=bit(PL,k*256+t);t=t*2+v;w=w*2+v}else w=w*2+bit(PL,k*256+200+Math.min(i,20))}
          w--;last=k;a=p+(w&1?-(w+1>>1):w>>1)}}
      row[x+1]=f;M[n]=a}
    const t=up;up=row;row=t;row.fill(0)}
  return M}
const inflate=async b=>new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
// gives back the header and one plain run of bytes: the map in two planes, then every table in order
async function open(buf){const u=new Uint8Array(buf),dv=new DataView(buf);if(u[0]!==83||u[1]!==76)throw Error('not a painting');const h=dv.getUint32(4,true),j=JSON.parse(new TextDecoder().decode(u.subarray(8,8+h)));let o=8+h;const ml=dv.getUint32(o,true);o+=4;
  const M=map(u.subarray(o,o+ml),j.W,j.H),t=await inflate(u.subarray(o+ml)),N=M.length,n=j.n;let size=2*N;for(const[,k,b]of j.cols)size+=n*k*b;for(const[,c,w]of j.tabs)size+=c*w;
  const raw=new Uint8Array(size);for(let i=0;i<N;i++){raw[i]=M[i]&255;raw[N+i]=M[i]>>8}let p=0,q=2*N;
  for(const[,k,b]of j.cols){if(b===1){let v=0;for(let i=0;i<n;i++)raw[q+i]=v=v+t[p+i]&255;p+=n}else for(let c=0;c<k;c++){let v=0;for(let i=0;i<n;i++){v=v+t[p+i]&255;raw[q+(i*k+c)*2+1]=v;raw[q+(i*k+c)*2]=t[p+n+i]}p+=2*n}q+=n*k*b}
  for(const[,c,w]of j.tabs){const s=w===72||w===216?3:1;for(let x=0;x<w;x++)for(let i=0;i<c;i++,p++)raw[q+i*w+x]=x<s?t[p]:raw[q+i*w+x-s]+t[p]&255;q+=c*w}
  return{j,raw}}
return{open,map}})();
if(typeof module!=='undefined')module.exports=Slots;
