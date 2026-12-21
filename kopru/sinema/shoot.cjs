// Compile a fixed topology Three.js scene and deterministic animation to the CPU rasterizer.
const fs=require('node:fs')
const kit=require('./set.cjs'),{T}=kit
const {person}=require('./actors.cjs')
const scene=new T.Scene(),cam=new T.PerspectiveCamera(40,16/9,.01,2000)
const opts=JSON.parse(process.argv[2]),frames=opts.seconds*24
const animate=require(process.argv[3])({...kit,person,scene,cam,seconds:opts.seconds,opts})
if(typeof animate!=='function')throw Error("Animation callback missing")
const meshes=[]
scene.traverse(m=>{if(m.isMesh)meshes.push(m)})
if(!meshes.length||meshes.length>4500)throw Error('Mesh budget')
function write(a){
 const b=Buffer.from(a.buffer,a.byteOffset,a.byteLength)
 for(let at=0;at<b.length;)at+=fs.writeSync(1,b,at,b.length-at)
}
const int=x=>write(new Int32Array([x]))
int(meshes.length)
let total=0
for(const m of meshes){
 const g=m.geometry,idx=g.index,p=g.attributes.position
 const n=Math.floor((idx?idx.count:p.count)/3)
 total+=n
 if(total>680000)throw Error("Triangle budget")
 const out=new Float32Array(n*13)
 const mat=Array.isArray(m.material)?m.material[0]:m.material
 const color=mat.color.clone().convertLinearToSRGB()
 for(let i=0,j=0;i<n;i++){
  for(let k=i*3;k<i*3+3;k++){
   let v=idx?idx.getX(k):k
   out[j++]=p.getX(v);out[j++]=p.getY(v);out[j++]=p.getZ(v)
  }
  out[j++]=255*color.r;out[j++]=255*color.g;out[j++]=255*color.b
  out[j++]=m.userData.glow||mat.emissiveIntensity&&mat.emissive?.getHex()&&mat.emissiveIntensity||0
 }
 int(n);write(out)
}
int(frames);int(4)
const buf=new Float32Array(18+17*meshes.length)
let moves=0
for(let i=0;i<frames;i++){
 const u=i/(frames-1)
 animate(u*opts.seconds,u)
 cam.updateProjectionMatrix();cam.updateMatrixWorld();scene.updateMatrixWorld(true)
 buf.set(cam.matrixWorld.elements);buf[16]=cam.projectionMatrix.elements[5];buf[17]=u*opts.seconds
 let j=18
 for(const m of meshes){
  const a=m.matrixWorld.elements
  if(i>0&&(Math.abs(buf[j+12]-a[12])+Math.abs(buf[j+13]-a[13])+Math.abs(buf[j+14]-a[14])+Math.abs(buf[j]-a[0]))>1e-5)moves++
  buf.set(a,j);buf[j+16]=0;j+=17
 }
 if(!buf.every(Number.isFinite))throw Error('Nonfinite transform')
 write(buf)
}
if(moves<frames*.15)throw Error('No object animation')
