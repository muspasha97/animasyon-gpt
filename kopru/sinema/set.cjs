// A tiny film set on top of Three.js. Metres, Y up, characters look along local +Z.
const T=require('./three.cjs')
const {PI,sin,cos,min,max}=Math
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z)
const clamp=t=>min(1,max(0,t))
const ease=t=>{t=clamp(t);return t*t*(3-2*t)}
const beat=(t,a,b)=>ease((t-a)/(b-a))
const pulse=(t,a,b,c,d)=>beat(t,a,b)-beat(t,c,d)
function group(p,x=0,y=0,z=0,yaw=0){
 const g=new T.Group();g.position.set(x,y,z);g.rotation.y=yaw;p.add(g);return g
}
const cube=new T.BoxGeometry(),ball=new T.SphereGeometry(1,14,10),detail=new T.SphereGeometry(1,26,18)
const mats=new Map()
function mesh(p,geo,c,x,y,z,sx=1,sy=1,sz=1,glow=0){
 if(!mats.has(c))mats.set(c,new T.MeshStandardMaterial({color:c}))
 const m=new T.Mesh(geo,mats.get(c));m.position.set(x,y,z);m.scale.set(sx,sy,sz);m.userData.glow=glow;p.add(m);return m
}
const block=(p,x,y,z,w,h,d,c,g=0)=>mesh(p,cube,c,x,y,z,w,h,d,g)
const oval=(p,x,y,z,w,h,d,c,g=0)=>mesh(p,max(w,h,d)>.115?detail:ball,c,x,y,z,w,h,d,g)
const cyl=(p,x,y,z,rt,rb,h,c,n=24,g=0)=>mesh(p,new T.CylinderGeometry(rt,rb,h,n),c,x,y,z,1,1,1,g)
function ring(p,x,y,z,r,t,c,g=0){
 const m=mesh(p,new T.TorusGeometry(r,t,6,36),c,x,y,z,1,1,1,g);m.rotation.x=PI/2;return m
}
function path(p,points,r,c,g=0){
 const curve=new T.CatmullRomCurve3(points.map(q=>V(...q)))
 return mesh(p,new T.TubeGeometry(curve,points.length*3,r,6,false),c,0,0,0,1,1,1,g)
}
const up=V(0,1,0)
function span(m,a,b){
 m.position.copy(a).lerp(b,.5);m.scale.y=max(.00001,a.distanceTo(b))
 m.quaternion.setFromUnitVectors(up,b.clone().sub(a).normalize());return m
}
function rod(p,a,b,r,c,end=r){
 return span(cyl(p,0,0,0,end,r,1,c,12),V(...a),V(...b))
}
function shade(p,x,y,z,w,d,c){
 return cyl(p,x,y,z,1,1,.0015,c,28).scale.set(w,1,d)
}
function look(cam,x,y,z,a,b,c,fov){
 cam.position.set(x,y,z);cam.lookAt(a,b,c);cam.fov=fov
}
function tea(p,x,y,z){
 const g=group(p,x,y,z)
 cyl(g,0,.011,0,.038,.034,.021,0x812415)
 cyl(g,0,.052,0,.028,.037,.066,0xb83e11)
 cyl(g,0,.096,0,.041,.028,.049,0xda5b14)
 cyl(g,0,.121,0,.042,.041,.004,0x632416)
 ring(g,0,.124,0,.042,.0035,0xffd592,1.05)
 ring(g,0,.008,0,.038,.003,0xeed4ac)
 for(let side of [-1,1])path(g,[[.024*side,.02,.028],[.021*side,.072,.021],[.03*side,.114,.03]],.0016,0xffc882,1.1)
 return g
}
module.exports={T,V,clamp,ease,beat,pulse,group,block,oval,cyl,ring,path,rod,span,shade,look,tea,mesh}
