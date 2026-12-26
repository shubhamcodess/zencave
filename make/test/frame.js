// node frame.js key '{"t":5,...}' ... : renders painting states to shots/frame.png; "still" writes the preview and the light it throws
const fs=require('fs'),z=require('zlib'),{PNG}=require('pngjs'),P=require('../../js/paintings.js'),D=__dirname+'/../';
const load=exports.load=k=>{const j=JSON.parse(fs.readFileSync(D+'packs/'+k+'.json'));return P[k](j,new Uint8Array(z.inflateSync(Buffer.from(j.data,'base64'))))};
const small=exports.small=async k=>{const b=fs.readFileSync(D+'../paint/'+k+'.bin'),{j,raw}=await require(D+'../js/slots.js').open(b.buffer.slice(b.byteOffset,b.byteOffset+b.length));return P[k](j,raw)};
if(require.main===module)(async()=>{const[k,...cs]=process.argv.slice(2),s=process.env.BIG?load(k):await small(k);
 if(cs[0]==='still'){s.light(5,JSON.parse(cs[1]));const o=Buffer.alloc(4800000);for(let p=0;p<1600000;p++){const v=(s.la[p*2]|s.la[p*2+1]<<8)*4;o[p*3]=s.out[v];o[p*3+1]=s.out[v+1];o[p*3+2]=s.out[v+2]}fs.writeFileSync(D+'raw/full_'+k+'.rgb',o);const q=[];for(let a=0;a<6;a++)q.push([...s.glow.slice(a*3,a*3+3)].map(v=>+v.toFixed(4)));fs.writeFileSync(D+'raw/z_'+k+'.json',JSON.stringify(q));console.log(k,s.n,JSON.stringify(q))}
 else{const n=cs.length,w=800,h=500,o=new PNG({width:w*2,height:h*Math.ceil(n/2)});let T=0;
 cs.forEach((c,q)=>{const p=JSON.parse(c);const t1=p.t??5;for(let t=T;t<t1;t+=.25)s.light(t,p);let t=performance.now();s.light(t1,p);T=t1;console.log(c,'ms',(performance.now()-t).toFixed(1),'glow',[...s.glow.slice(12,15)].map(v=>v.toFixed(3)).join());for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=(y*2*1600+x*2)*2,v=(s.la[i]|s.la[i+1]<<8)*4,d=((y+(q>>1)*h)*w*2+x+(q%2)*w)*4;for(let e=0;e<4;e++)o.data[d+e]=s.out[v+e]}});
 fs.writeFileSync(D+'shots/frame.png',PNG.sync.write(o))}})()
