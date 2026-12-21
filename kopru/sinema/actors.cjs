// Articulated miniature actors. The hand target drives a two-link arm and its glass.
const {T,V,group,oval,cyl,block,ring,path,rod,span,shade,tea,clamp,pulse}=require('./set.cjs')
const {sin,cos,PI,abs,max,min,sqrt}=Math
const ink=0x201928,cream=0xffebc8
function chain(root,c1,c2,r1,r2,r3){
 const upper=cyl(root,0,0,0,r2,r1,1,c1,14)
 const lower=cyl(root,0,0,0,r3,r2,1,c2,14)
 const joint=oval(root,0,0,0,r2,r2,r2,c2)
 return (a,b,c)=>{span(upper,a,b);span(lower,b,c);joint.position.copy(b)}
}
function elbow(a,b,s){
 const dir=b.clone().sub(a),length=dir.length()
 dir.normalize()
 const bend=V(s*.45,-1,-.46)
 bend.addScaledVector(dir,-dir.dot(bend)).normalize()
 const along=(length*length+.292**2-.32**2)/(2*max(.001,length))
 return a.clone().addScaledVector(dir,along).addScaledVector(bend,sqrt(max(.0004,.292**2-along**2)))
}
function person(parent,opts={}){
 const {x=0,z=0,yaw=0,shirt=0x255262,skin=0xe4a076,hair=0x372027,
  long=false,seated=false,glass=false,phase=0,hand=1,glasses=false,scale=1,pants=0x25273b}=opts
 const root=group(parent,x,0,z,yaw);root.scale.setScalar(scale)
 const base=seated?.5:.885
 const hips=group(root,0,base,0),body=group(hips),head=group(body,0,.81,.015)
 const face=group(head)
 const shadows=group(root)
 shade(shadows,0,.005,0,.34,.245,0x49323a)
 shade(shadows,0,.006,0,.245,.172,0x392b34)
 // Tailored torso, collar, sleeves
 oval(hips,0,.014,0,.203,.129,.147,pants)
 cyl(body,0,.269,0,.207,.181,.425,shirt,22).scale.z=.702
 oval(body,0,.464,0,.234,.112,.146,shirt)
 cyl(body,0,.114,0,.19,.192,.065,shirt,22).scale.z=.73
 cyl(body,0,.574,0,.088,.091,.19,skin)
 ring(body,0,.56,0,.092,.014,long?0xf0c175:shirt).scale.z=.84
 if(long){
  path(body,[[-.099,.55,.063],[-.06,.466,.14],[0,.397,.146],[.06,.466,.14],[.099,.55,.063]],.004,0xfac467)
  oval(body,0,.394,.15,.018,.021,.009,0xffca5b)
 }else{
  for(const s of [-1,1]){
   const lapel=block(body,s*.065,.518,.127,.102,.085,.024,shirt)
   lapel.rotation.z=s*.55
  }
  for(let j=0;j<4;j++)oval(body,0,.446-.077*j,.15-j*.004,.009,.009,.006,0xbe8764)
 }
 // Cheeks, eyelids, brow pose, asymmetric hair parting.
 oval(face,0,.018,0,.224,.241,.207,skin)
 oval(face,0,-.055,.04,.197,.156,.172,skin)
 const eyes=[]
 for(const s of [-1,1]){
  oval(face,s*.215,-.021,0,.046,.066,.04,skin)
  oval(face,s*.231,-.02,.027,.018,.037,.014,0xc27360)
  if(long){
   oval(face,s*.232,-.096,.026,.017,.027,.017,0xffc252)
   oval(face,s*.121,-.065,.17,.042,.018,.009,0xe88973).rotation.y=s*.52
  }
  const eye=group(face,s*.083,.009,.196,s*.34)
  oval(eye,0,0,0,.03,.041,.016,0x241827)
  oval(eye,-.008,.014,.015,.009,.011,.004,0xfff6d8,1.1)
  if(long)path(eye,[[0,.037,.008],[s*.027,.023,.007],[s*.04,.035,0]],.005,ink)
  const brow=group(face,s*.086,.087,.183,s*.33)
  path(brow,[[-.04,-s*.001,0],[-.009,.012,.006],[.03,.006,.001],[.043,0,0]],long?.008:.012,long?0x9b562c:hair)
  eyes.push({eye,brow,s})
  if(glasses){
   ring(face,s*.092,.012,.214,.072,.006,ink).rotation.set(0,s*.2,0)
   rod(face,[s*.159,.035,.198],[s*.233,.024,.01],.006,ink)
  }
 }
 if(glasses)rod(face,[-.023,.015,.23],[.023,.015,.23],.006,ink)
 oval(face,0,-.034,.21,.023,.022,.023,skin)
 const lips=group(face,0,-.104,.201)
 oval(lips,0,0,0,.044,.015,.008,0x762c36)
 oval(lips,0,-.005,.005,.027,.007,.005,0xef8772)
 path(face,[[-.047,-.095,.194],[0,-.108,.203],[.047,-.095,.194]],.004,0x792f39)
 const cap=group(head)
 oval(cap,0,.142,-.045,.245,.179,.228,hair)
 oval(cap,0,.05,-.133,.232,.215,.131,hair)
 for(let s of [-1,1]){
  oval(cap,s*.203,.098,-.035,.05,.143,.121,hair)
  if(long){
   const curl=oval(cap,s*.203,-.128,-.091,.088,.316,.158,hair)
   curl.rotation.z=s*.08
   oval(cap,s*.217,-.297,-.074,.079,.168,.117,hair)
   const streak=oval(cap,s*.199,-.064,.073,.036,.221,.031,hair===0xf4b83e?0xffce61:hair)
   streak.rotation.z=s*.087
  }
 }
 if(long)oval(cap,0,-.137,-.184,.258,.344,.121,hair)
 const fringe=oval(cap,-.066,.193,.132,.189,.09,.099,hair)
 fringe.rotation.z=.42
 oval(cap,.143,.154,.121,.108,.084,.084,hair).rotation.z=-.65
 if(!long)for(let i=0;i<5;i++){
  const tuft=oval(cap,(i-2)*.066,.252-.016*abs(i-2),.058,.088,.085,.12,hair)
  tuft.rotation.z=-.57
 }
 // Legs and soles are animated independently, arms follow wrist targets.
 const arms=[],legs=[]
 for(const s of [-1,1]){
  const shoulder=oval(root,0,0,0,.081,.09,.079,shirt)
  const palm=group(root)
  oval(palm,0,0,0,.055,.055,.061,skin)
  oval(palm,-s*.034,.031,.017,.029,.026,.047,skin)
  arms.push({s,shoulder,palm,move:chain(root,shirt,shirt,.08,.059,.042)})
  const foot=group(root)
  oval(foot,0,.061,.047,.081,.066,.146,ink)
  oval(foot,0,.034,.054,.084,.029,.148,cream)
  legs.push({s,foot,move:chain(root,pants,pants,.102,.079,.056)})
 }
 const cup=glass?tea(root,0,0,0):null
 function pose(t,o={}){
  const {talk=0,sip=0,step=0,walking=0,turn=0,nod=0,gesture=0,lean=0}=o
  const f=t+phase,walk=walking
  const bob=.006*sin(2.3*f)+walk*.022*(-cos(step*2))
  hips.position.y=base+bob
  body.rotation.x=lean+.018*sin(f*1.87)+.04*talk+.095*sip
  body.rotation.y=.085*walk*sin(step)
  head.rotation.set(nod-.13*sip+.046*talk*cos(6*f)+.024*sin(f*2.3),turn+.045*sin(f*1.57),.037*sin(f*1.74))
  const blink=1-.964*pulse(f%3.48,1.19,1.26,1.29,1.38)
  for(const {eye,brow,s} of eyes){
   eye.scale.y=blink
   brow.position.y=.086+.009*talk*(1+sin(7*f+s))
   brow.rotation.z=.06*s*cos(2.8*f)
  }
  lips.scale.y=.39+talk*(.55+.57*(1+sin(19*f+.8*sin(8*f))))
  lips.scale.x=1-.17*talk*sin(15*f)
  for(const {s,foot,move} of legs){
   const cycle=step+(s<0?PI:0),stride=walk*.247*cos(cycle)
   const lift=walk*.105*max(0,-sin(cycle))
   const a=V(s*.105,base+bob,0)
   const c=V(s*.124,.091+lift,seated?.36+s*.046:stride)
   const b=seated?V(s*.144,.49,.39):a.clone().lerp(c,.5).add(V(0,0,.088+.16*lift+lift*.94))
   move(a,b,c);foot.position.set(c.x,lift,c.z)
   foot.rotation.x=walk*.16*sin(cycle)
  }
  for(const {s,palm,shoulder,move} of arms){
   const a=V(s*.197,.47,.013).applyEuler(body.rotation).add(hips.position)
   const target=seated?V(s*.181,.831,.435):V(s*.243,base-.104+bob,-s*.227*walk*cos(step))
   if(cup&&s===hand){
    const lip=V(0,-.103,.214).applyEuler(head.rotation).add(head.position).applyEuler(body.rotation).add(hips.position)
    const tilt=sip*.55
    const rim=V(0,.122,-.035).applyAxisAngle(V(1,0,0),-tilt)
    const goal=lip.sub(rim).add(V(0,0,.012))
    cup.position.copy(V(s*.144,.786,.501)).lerp(goal,sip)
    cup.position.z+=.069*sin(PI*sip)
    cup.rotation.x=-tilt
    target.copy(cup.position).add(V(s*.061,.056,-.007))
   }else{
    target.add(V(s*.052*gesture,.192*gesture,-.082*gesture))
   }
   shoulder.position.copy(a);move(a,elbow(a,target,s),target);palm.position.copy(target)
  }
 }
 pose(0)
 return {root,head,body,pose,cup}
}
module.exports={person}
