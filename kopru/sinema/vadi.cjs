// Şafak Vadisi • deterministik Three.js sahnesi
const T = require('./three.cjs'), fs=require('fs')
const {sin,cos,PI,exp,pow}=Math, TAU=PI*2
const plan=JSON.parse(process.argv[2])
let seed=8421
const rand=()=> (seed=(1664525*seed+1013904223)>>>0)/4294967296
const range=(a,b)=>a+(b-a)*rand()
const world=new T.Scene(), cam=new T.PerspectiveCamera(42,16/9,.05,1200)
const parts=[], balloons=[]
let v=[]
function tri(a,b,c,col,shade=1,light=0) {
  v.push(...a,...b,...c,(col>>16)*shade,((col>>8)&255)*shade,(col&255)*shade,light)
}
function quad(a,b,c,d,col,shade=1,light=0) {
  tri(a,b,c,col,shade,light);tri(c,d,a,col,shade,light)
}
function flush(parent=world) {
  const arr=new Float32Array(v), p=new Float32Array(9*v.length/13)
  for(let i=0,j=0;i<v.length;i+=13,j+=9)p.set(arr.subarray(i,i+9),j)
  const g=new T.BufferGeometry().setAttribute('position',new T.BufferAttribute(p,3))
  g.computeBoundingSphere()
  const mesh=new T.Mesh(g,new T.MeshStandardMaterial({side:T.DoubleSide}))
  parent.add(mesh);parts.push([mesh,arr]);v=[]
}
function box(x,y,z,w,h,d,c,lit=0){
  const q=Array.from({length:8},(_,i)=>[x+((i&1)-.5)*w,y+((i>>1&1)-.5)*h,z+((i>>2)-.5)*d])
  for(let f of [[4,5,7,6],[1,0,2,3],[0,4,6,2],[5,1,3,7],[6,7,3,2],[0,1,5,4]])quad(...f.map(i=>q[i]),c,1,lit)
}
function tube(a,b,r,c,n=5){
 const A=new T.Vector3(...a),B=new T.Vector3(...b),axis=B.clone().sub(A).normalize()
 const u=axis.clone().cross(new T.Vector3(0,0,1)).normalize(), w=axis.clone().cross(u)
 function pt(p,i){return p.clone().addScaledVector(u,r*cos(i*TAU/n)).addScaledVector(w,r*sin(i*TAU/n)).toArray()}
 for(let i=0;i<n;i++)quad(pt(A,i),pt(A,i+1),pt(B,i+1),pt(B,i),c)
}
function lathe(x,y,z,profile,n,col,rough=0,seed=1){
 const rings=profile.map(([r,h])=>Array.from({length:n},(_,i)=>{
   const a=TAU*i/n, k=r*(1+rough*(sin(3*a+seed)*.65+cos(a*5-h*.08)*.42+rand()*.36))
   return [x+k*cos(a)+h*rough*.35,y+h+rough*r*.14*sin(2*a+seed),z+k*sin(a)]
 }))
 for(let j=1;j<rings.length;j++)for(let i=0;i<n;i++){
   const a=rings[j-1],b=rings[j],k=(i+1)%n
   quad(a[i],b[i],b[k],a[k],Array.isArray(col)?col[j-1]:col,1-rough*rand()*.4)
 }
}
function ground(x,z){
 let d=x-10*sin(.05*z)
 return -5+Math.min(8,d*d*.009)+3*sin(.09*x+.04*z)+1.9*sin(.17*z-.13*x)+.55*cos(.45*x-.17*z)+.5*sin(.49*z)
}
const subject=new T.Group(), wheels=[], extras=[]
world.add(subject)
const paints={red:0xd32c28,blue:0x168bb6,gold:0xfeb034,pink:0xd95191,green:0x159573,white:0xfff4db,black:0x19283b}
const enamel=paints[plan.paint],cream=0xffe2af,navy=0x142835
const sea=plan.world==='sea',rail=plan.world==='rail',road=plan.world==='road',rocket=plan.world==='launch'
if(plan.world==='valley'){
// Staggered ridgelines at different distances
for(let l=0;l<5;l++){
 const z=-110-l*74
 function ridge(x){return [x,10+6*l+7*sin(x*.028+l*4)+3*cos(x*.095+l)+1.1*sin(x*.4+l)+rand()*1.4,z+sin(x*.024)*18]}
 let p=ridge(-600)
 for(let x=-598;x<602;x+=2){let q=ridge(x);quad([p[0],-40,p[2]],[q[0],-40,q[2]],q,p,0x453a62,1);p=q}
}
for(let i=-70;i<=70;i++) for(let j=-90;j<=38;j++){
 const f=(a,b)=>[2*a,ground(a*2,b*2),2*b]
 quad(f(i,j),f(i,j+1),f(i+1,j+1),f(i+1,j),0x995f5e,range(.86,1))
}
flush()
function chimney(x,z,h,r) {
 const y=ground(x,z)-2.6
 const w=range(.18,.47), s=rand()*6
 const profile=[[1.42,-.17],[1.09,.13],[.72,.34],[w+.12,.52],[w+.11,.56],[w+.07,.61],[w,.79],[w*.98,.83],[w*1.36,.85],[w*1.14,.92],[.05,1],[0,1.005]]
 lathe(x,y,z,profile.map(([a,b])=>[r*a,b*h]),10,[0x986064,0xc48470,0xe2a580,0xd69679,0xebb58f,0xeeb994,0xbf7860,0x884550,0x944f49,0xbd7760,0xd89a70],.23,s)
 if(h>11 && rand()>.5)for(let i=0;i<3;i++)box(x+(i-1)*.75,y+h*.56,z+r*(w-.015),.36,.65,r*.22,rand()>.6?0xffb039:0x291e36,rand()>.75?.6:0)
}
for(let i=0;i<355;i++){
 let x=range(-104,104),z=range(-133,21)
 if(Math.abs(x-10*sin(z*.05))<13 || (z>-3&&Math.abs(x)<31))continue
 const h=range(4,23);chimney(x,z,h,h*range(.17,.32))
}
for(let [x,z,h,r] of [[-19,13,20,4.7],[-14,11,14,4.3],[24,8,16,4.5],[19,11,12,4],[25,17,21,5],[-27,-5,22,5],[-6,-22,13,4],[14,-18,16,3.8]])chimney(x,z,h,r)
flush()
for(let i=0;i<420;i++){
 const x=range(-55,64),z=range(-84,6),y=ground(x,z)-.9
 if(rand()<.38){
  let w=range(1.4,4),h=range(1.7,4.4)
  box(x,y+h*.5,z,w,h,2.4,0xe7ab87);box(x,y+h,z,w+.18,.22,2.54,0x9d4a3c)
  for(let k=-1;k<=1;k++)box(x+k*w*.26,y+h-.68,z+1.217,.24,.43,.04,rand()>.4?0xffac45:0x2d2536,.9)
 }else lathe(x,y,z,[[.5,0],[.72,1.65],[.45,2.9],[0,range(3.1,5.5)]],6,0x224448,.21,i)
}
flush()
const palettes=[
 [0xb52332,0xff672e,0xffd591,0x103856],[0x0c4565,0x1c9fa4,0xffdd89,0xbb3837],
 [0xb66022,0xfca82e,0xffdf9f,0x883342],[0x71274f,0xe54b58,0xffcea4,0x461a48]]
function balloon(x,y,z,size,palette,id){
 const group=new T.Group();world.add(group)
 const c=palettes[palette], N=id<4?128:48, M=id<4?40:24
 const ring=[]
 for(let j=0;j<=M;j++){
  let u=j/M, r= u<.46 ? 1.06+u*12.7-u*u*4.3 : 6*Math.sqrt(Math.max(0,1-((u-.594)/.406)**2))
  ring.push(Array.from({length:N},(_,i)=>{
   const a=i/N*TAU,bulge=1-.035*(1+cos(16*a)),k=r*bulge
   return [k*cos(a),2.87+u*13.48,k*sin(a)]
  }))
 }
 for(let j=0;j<M;j++)for(let i=0;i<N;i++){
  let u=(j+.5)/M,k=(i+1)%N,b=(i+.5)*16/N, a=Math.floor(b)%2
  let diamond=Math.abs((b%2)-1)
  let color=c[a]
  if(Math.abs(u-.59)<.15*(1-diamond))color=c[2]
  if(Math.abs(u-.59)<.093*(1-diamond))color=c[3]
  if(Math.abs(u-.59)<.04*(1-diamond))color=c[2]
  if((u>.79&&u<.85)||(u>.28&&u<.33))color=c[2]
  if(u<.18||u>.93)color=c[3]
  if(u<.055)color=c[0]
  quad(ring[j][i],ring[j+1][i],ring[j+1][k],ring[j][k],color,(1-.055*(j%2))*(.97-.08*cos(b*TAU)),-1)
 }
 box(0,.44,0,1.97,.95,1.46,0xb3723d)
 box(0,.92,0,2.04,.17,1.53,0x5c2925)
 box(0,.06,0,2,.14,1.49,0x472736)
 for(let j=1;j<7;j++)box(0,.11+j*.11,0,1.98,.026,1.48,0x81502e)
 if(!id){
  for(let i=-12;i<=12;i++) for(let j=1;j<8;j++) box((i+.4*(j%2))*.076,.068+j*.107,0,.07,.078,1.49,(i*j)%3?0xbc8345:0x995427)
  for(let i of [-1,1])for(let k of [-1,1])lathe(i*.7,.32,k*.82,[[.04,0],[.143,.075],[.144,.23],[.09,.33],[.04,.39],[.068,.44],[0,.47]],8,0xc7a470)
 }
 for(let s of [-1,1])for(let k of [-1,1]){
  box(s*.84,.48,k*.725,.085,.92,.058,0x563529)
  tube([s*.91,.87,k*.64],[s*.58,2.23,k*.43],.034,0x3c262c)
  tube([s*.58,2.23,k*.43],[s*1.46,3.86,k*1.05],.022,0x292339)
 }
 box(0,2.19,0,1.26,.14,.98,0x342534)
 for(let s of [-1,1])box(s*.22,2.29,0,.24,.23,.24,0x614443)
 group.scale.setScalar(size)
 flush(group)
 const flame=new T.Group();group.add(flame);flame.position.set(0,2.35,0)
 for(let i=0;i<12;i++){
  const point=k=>[cos(TAU*k/12)*.195,0,sin(TAU*k/12)*.195]
  tri(point(i),[0,1.7,0],point(i+1),0xffdc72,1,4)
 }
 flush(flame)
 balloons.push({id,x,y,z,group,flame})
}
palettes.push([enamel,({blue:0x35c5df,green:0x45c990,black:0x536479,white:0xd1b994,gold:0xff7e21,pink:0xf880a5})[plan.paint]||0xff672e,0xffd591,0x103856])
balloon(0,11,0,1,4,0)
balloon(-26,20,-28,.82,1,1);balloon(36,15,-26,.8,2,2);balloon(-48,30,-59,.94,2,3)
for(let i=4;i<58;i++){
 let x=range(-165,165),z=range(-235,-50), y=range(11,59)
 if((x>43 && x<111 && y>39 && z<-145)||Math.abs(x)<11||balloons.some(b=>Math.hypot((b.x/(46-b.z)-x/(46-z)),(b.y-16)/(46-b.z)-(y-16)/(46-z))<.077))continue
 balloon(x,y,z,range(.54,1.2),i%4,i)
}
}else{
 // Forest ridges, old waterfront and mountain road.
 const waves=sea?1:0
 for(let j=0;j<3;j++)for(let i=-18;i<=18;i++){
  let h=range(11,42)+j*6,r=range(22,43),x=i*16,z=-70-j*38
  lathe(x,-3,z,[[r,0],[r*.53,h*.58],[r*.1,h*.94],[0,h]],10,
  [0x254955,0x456176,0xebd8b9],.32,i)
 }
 if(sea){
  for(let i=-95;i<95;i++)for(let j=-45;j<40;j++){
   let a=i*2,b=j*2
   quad([a,0,b],[a,0,b+2],[a+2,0,b+2],[a+2,0,b],0x226e84,1,-2)
  }
  box(0,.1,-43,320,1.4,20,0x91625a)
  for(let i=-23;i<=23;i++){
   let x=6*i,h=range(2,9),z=range(-40,-36)
   box(x,h*.5,z,5.7,h,5,i%2?0xfbc59b:0xefa981)
   box(x,h,z,5.9,.55,5.3,0xb74835)
   for(let a=-2;a<=2;a++)for(let b=1.5;b<h-.45;b+=1.5)
    box(x+a,b,z+2.53,.54,.84,.13,rand()<.3?0xffac3b:0x263d53,.85)
  }
  for(const x of [-25,35]){
   for(const z of [-28,-33])box(x,10,z,1,21,1,0xe7c399)
   box(x,19,-30.5,1,1,6,0xf0d9b9)
  }
  box(0,9,-30.5,180,.65,5,0x564557)
  for(let x=-68;x<=74;x+=2){
   let h=u=>11+9*((u-5)/30)**2
   let f=u=>[u,h(u),-28]
   if(x>=-25&&x<=33){tube(f(x),f(x+2),.13,navy);tube([x,9,-28],f(x),.04,navy)}
   box(x,9.5,-28,.18,.22,.18,0xffb53c,1.7)
  }
 }else{
  for(let x=-144;x<144;x+=3)for(let z=-93;z<90;z+=3){
   let y=-.03
   quad([x,y,z],[x,y,z+3],[x+3,y,z+3],[x+3,y,z],0x52795c)
  }
  if(road||rail){
   for(let x=-120;x<120;x+=2)for(let z=-3.5;z<3.5;z++)
    quad([x,0,z],[x,0,z+1],[x+2,0,z+1],[x+2,0,z],road?0x434355:0x805f50)
   for(let x=-150;x<150;x+=rail?.73:5)box(x,.014,0,rail?.25:2,.045,rail?2.2:.17,rail?0x473239:cream)
   for(let side of [-1,1])for(let x=-100;x<100;x++)box(x,.055,side*(rail?.73:3.2),1,.08,.14,rail?0xb2ac9e:cream)
  }
  for(let i=0;i<480;i++){
   let x=range(-112,112),z=range(-66,-9),h=range(1.2,8)
   if(plan.world==="stage" && Math.hypot(x,z)<33)continue
   box(x,h/4,z,.3,h*.5,.3,navy)
   for(let j=0;j<3;j++)lathe(x,h*(.12+j*.21),z,[[h*(.27-j*.045),0],[0,h*.5]],8,j==2?0x347c62:0x125454,.1,i)
  }
 }
 flush()
 if(sea){
  for(let j=0;j<4;j++)box(0,.15+j*.26,0,10.7+j*.74,.38,2.8+j*.27,j===3?enamel:navy)
  for(let j=0;j<2;j++){
   let y=1.72+j*1.51
   box(-.3,y,0,10-j*1.6,1.48,3.3,cream)
   for(let i=-5+j;i<=5-j;i++)box(i*.87-.3,y+.08,0,.62,.76,3.36,navy)
   box(-.25,y+.78,0,11-j*1.3,.2,3.9,enamel)
  }
  box(2.2,4.55,0,2.9,1.18,2.85,cream);box(2.2,4.65,0,3,.58,2.92,navy)
  box(2.2,5.21,0,3.4,.23,3.3,cream)
  lathe(-1.35,4,0,[[.74,0],[.72,.37],[.71,1.54],[.72,1.96],[0,1.96]],16,[navy,enamel,navy,navy])
  for(let x of [-4.65,4.7]){
   box(x,4.46,0,.09,5.17,.09,navy);box(x,7.1,0,.15,.2,.15,0xffc452,2)
   tube([x,7,0],[x*1.26,1.04,0],.026,navy)
  }
  for(let s of [-1,1])for(let k=-6;k<=6;k++){
   box(k,1.48,s*1.89,.045,.77,.045,cream)
   box(k,1.85,s*1.89,1,.05,.045,cream)
  }
  for(let i=0;i<130;i++){
   const x=range(-14,6),z=(2.02+(6-x)*range(.015,.16))*(i%2?1:-1)
   box(x,range(.08,.26),z,range(.15,.91),.075,range(.035,.13),0xc3e9e7,.66)
  }
 }else if(rail||road){
  const len=rail?8:4.55,h=rail?2.95:1.25
  box(0,.71,0,len,.87,2,enamel);box(0,.4,0,len+.14,.17,2.05,navy)
  if(road){
   for(const side of [-1,1]){
    const a=[-1.85,1.1,side*.94],b=[-1.39,1.94,side*.84],c=[.75,1.94,side*.84],d=[1.52,1.1,side*.94]
    quad(a,b,c,d,0x295070)
    for(const [q,w] of [[a,b],[c,d]]){
     let mirror=t=>[t[0],t[1],-t[2]]
     quad(q,w,mirror(w),mirror(q),0x426983)
     tube(q,w,.055,enamel)
    }
    box(-.25,1.5,side*.92,.095,.85,.07,navy)
    box(.93,1.25,side*1.02,.25,.16,.17,navy)
    box(-.26,.99,side*1.01,.25,.052,.05,cream)
    box(-2.28,.87,side*.7,.08,.2,.46,0xff2416,1.4)
   }
   box(-.32,1.925,0,2.22,.11,1.82,enamel)
   box(2.29,.78,0,.08,.29,.88,navy)
  }else box(0,1.16+h*.29,0,len*.72,h*.63,1.87,navy)
  if(rail)box(0,1.16+h*.61,0,len*.75,.17,2,rail?cream:enamel)
  if(rail)for(let i=-2;i<=2;i++)box(i*len*.17-(rail?0:.2),1.16+h*.29,0,.085,h*.63,1.91,rail?cream:enamel)
  if(rail){
   box(0,1.26,0,8,.25,2.05,cream)
   for(let x of [-3.55,3.55]){
    box(x,1.92,0,.62,1.63,1.78,navy);box(x,2.84,0,1.36,.17,2.02,enamel)
   }
   tube([-1.3,3.02,0],[0,4,0],.065,navy);tube([0,4,0],[1.3,3.02,0],.065,navy)
   box(0,4,0,.11,.11,1.28,navy)
  }
  for(let z of [-.72,.72])box(len*.51,.86,z,.13,.26,.4,0xffcb6b,1.7)
  for(let x of [-len*.31,len*.31])for(let z of [-.99,.99]){
   const pivot=new T.Group();pivot.position.set(x,.47,z);subject.add(pivot)
   flush(subject)
   const axle=new T.Group();pivot.add(axle);axle.rotation.x=PI/2
   lathe(0,-.19,0,[[0,0],[.43,0],[.43,.38],[0,.38]],18,0x172333)
   lathe(0,-.2,0,[[0,0],[.25,0],[.25,.4],[0,.4]],12,cream)
   for(let j=-1;j<=1;j++)box(.095*j,0,0,.041,.42,.29,navy)
   flush(axle);wheels.push(pivot)
  }
 }else if(rocket){
  lathe(0,0,0,[[.74,0],[.73,.58],[1.07,.97],[1.07,4.92],[.86,5.62],[.36,6.56],[0,7.07]],32,[navy,enamel,cream,enamel,enamel,cream])
  for(let x of [-1.02,1.02])box(x,1.1,0,.51,1.87,.33,enamel)
  box(0,3.72,1.04,.84,.84,.12,navy)
  lathe(0,-2.87,0,[[0,0],[.43,1.45],[.62,2.86]],16,0xffb52d,0)
 }
 if(v.length)flush(subject)
}
for(const a of plan.objects){
 const g=new T.Group();world.add(g)
 const c=paints[a.color]
 if(a.shape==='box')box(0,0,0,1,1,1,c)
 else if(a.shape==='sphere')lathe(0,0,0,Array.from({length:17},(_,k)=>[.5*sin(k*PI/16),-.5*cos(k*PI/16)]),20,c)
 else lathe(0,0,0,[[0,-.5],[.5,-.5],[a.shape==='cone'?0:.5,.5],[0,.5]],18,c)
 for(let j=12;j<v.length;j+=13)v[j]=-.5
 flush(g);g.scale.set(a.w/10,a.h/10,a.d/10);extras.push([g,a])
}
// Fit the virtual set to its moving subject rather than a fixed focal point.
const bounds=new T.Box3()
for(const [,a] of extras){
 for(const u of [0,1])for(const k of [-.5,.5]){
  bounds.expandByPoint(new T.Vector3(a.x+a.dx*u+a.w*k,a.y+a.dy*u+a.h*k+(a.motion==="arc"&&k>0?35:0),a.z+a.dz*u+a.d*k))
 }
}
const span=bounds.getSize(new T.Vector3()).multiplyScalar(.1)
const center=bounds.getCenter(new T.Vector3()).multiplyScalar(.1)
const setSize=Math.max(5,Math.hypot(span.x,span.z)*.94,span.y*1.78)
const write=a=>fs.writeSync(1,Buffer.from(a.buffer)),floats=(...a)=>write(new Float32Array(a)),int=n=>write(new Int32Array([n]))
int(parts.length)
for(let [m,a] of parts){int(a.length/13);write(a)}
function pulse(t,start,dur){return 1/(1+exp((start-t)*12))/(1+exp((t-start-dur)*8))}
const frames=plan.seconds*24
int(frames);int(['dawn','day','sunset','night'].indexOf(plan.light))
for(let frame=0;frame<frames;frame++){
 const phase=frame/(frames-1),t=15*phase,sec=frame/24
 const speed={slow:.65,normal:1,fast:1.45}[plan.pace]
 const clock=t*speed
 if(plan.world==='valley'){

 for(let {id,x,y,z,group:g,flame:f} of balloons){
  let p=id ? pulse((t+id*1.65)%12,2,2):pulse(t,5.44,2.32)+pulse(t,11.95,1.65)
  let h=id?0:1.4/(1+exp(7.6-t))+1.2/(1+exp(14-t))
  g.position.set(x+.61*clock,y+.36*clock+h+.22*sin(t*.74+id),z-.17*t)
  g.rotation.set(.022*sin(t*.82+id),.08*t+.29*id,.034*cos(t*.84+id))
  g.userData.glow=p*(.93+.07*sin(35*t))
  f.scale.setScalar(.001+p*(.94+.07*sin(33*t)))
 }
 const {x,y,z}=balloons[0].group.position
 if(t<5){
  cam.position.set(-12+3*t,9.6+1.65*t,47-2.18*t)
  cam.lookAt(x+7,y+6.7,z)
  cam.fov=40
 }else if(t<9){
  let u=(t-5)/4
  cam.position.set(x-7+13*u,y+1.8+u*3,z+10+4*sin(PI*u))
  cam.lookAt(x+.8,y+2.85+u*.83,z)
  cam.fov=40+7*u
 }else{
  let u=(t-9)/6
  cam.position.set(x+17-24*u,y+11+10*u,z+23+27*u)
  cam.lookAt(x+5+6*u,y+8.35-u*4,z)
  cam.fov=45
 }
 if(plan.lens!=='film'){
   let a=plan.lens==='orbit'?-.88+phase*1.76:-.45+phase*.64
   let r=plan.lens==='wide'?51:plan.lens==='close'?24:34
   cam.position.set(x+r*sin(a),y+5+phase*10,z+r*cos(a));cam.lookAt(x+2,y+8,z);cam.fov=44
 }
 }else{
   const velocity=(sea?1.6:rail?3.4:road?5.6:0)*speed
   const rise=rocket?3+65*phase**2*speed:0
   const x=velocity*(t-7.5)
   subject.position.set(x,sea?.095*sin(clock*2.27):rise,road?1.36:0)
   if(sea)subject.rotation.set(.021*sin(clock*1.6),0,.012*cos(clock*2.27))
   for(const wheel of wheels)wheel.rotation.z=-x/.43
   const y=rise+(sea?2.75:rail?1.83:road?1:rocket?2.75:4)
   const z=subject.position.z, size=sea?14:rail?10:road?6:rocket?13:setSize
   const angle=plan.lens==='orbit'?phase*PI*1.63:plan.lens==='film'?
     (t<5?.77-.12*t:t<9?-.71+.19*(t-5):.36+.14*(t-9)):.21+.51*phase
   const dist=size*(plan.lens==='wide'?1.99:plan.lens==='close'?.81:plan.lens==='film'?(t<5?1.39-.057*t:t<9?.83:1.1+phase*.47):1.35)
   const h=rocket?-.18+.19*phase:plan.lens==='film'?(t<5?.51-.075*t:t<9?.16:.23+.09*(t-9)):.29
   cam.position.set(x+dist*sin(angle),y+h*size,z+dist*cos(angle))
   if(plan.world==="stage"){
    cam.position.add(center).sub(new T.Vector3(0,4,0))
    cam.lookAt(center)
   }else cam.lookAt(x,y,z)
   cam.fov=45
 }
 for(const [g,a] of extras){
   const u=phase*phase*(3-2*phase)
   g.position.set((a.x+a.dx*u)/10,(a.y+a.dy*u)/10,(a.z+a.dz*u)/10)
   if(a.motion==='float')g.position.y+=.48*sin(clock*1.7)
   if(a.motion==='arc')g.position.y+=14*u*(1-u)
   if(a.motion==='spin')g.rotation.y=clock
   if(a.motion==='roll')g.rotation.z=-u*a.dx/Math.max(.5,a.h/2)
 }
 cam.updateProjectionMatrix();cam.updateMatrixWorld();world.updateMatrixWorld()
 floats(...cam.matrixWorld.elements,cam.projectionMatrix.elements[5],t)
 for(let [m] of parts)floats(...m.matrixWorld.elements,m.parent.userData.glow||0)
}
