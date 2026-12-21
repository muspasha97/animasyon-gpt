// Kırmızı Fincan • four-beat animation, six seated guests and three arrivals.
module.exports=function({scene,cam,opts,person,V,group,block,oval,cyl,ring,path,rod,shade,look,beat,pulse,clamp}){
 const {PI,sin,cos,floor}=Math
 const ink=0x21232e, trim=0x393645,red=0xb42f3b,wine=0x781d31, brass=0xd79955,ivory=0xffeed0,
  gray=0x696b79,wall=0x595566,walnut=0x8e4936
 const G=(...a)=>group(scene,...a)
 // Checker tiles, stepped skirting and paneled walls.
 for(let i=-9;i<=9;i++)for(let j=-16;j<8;j++)block(scene,i*.6,-.026,j*.6,.599,.05,.599,(i+j)%2?0x675461:0x796775)
 for(const s of [-1,1]){
   block(scene,s*3.09,2,-4.6,4.7,4.06,.15,wall)
   block(scene,s*3.09,.61,-4.48,4.7,1.22,.12,wine)
   block(scene,s*3.09,1.22,-4.39,4.7,.052,.1,brass)
   block(scene,s*3.09,.092,-4.39,4.7,.182,.1,ink)
   for(let j=0;j<21;j++)block(scene,s*(.82+.23*j),.63,-4.407,.021,1.14,.026,red)
   block(scene,s*5.32,2.1,0,.1,4.2,9.35,trim)
   for(let i=0;i<7;i++){
    block(scene,s*5.22,2.01,i*1.32-4, .13,2.47,1.24,0x698496,.88)
    block(scene,s*5.13,1.97,i*1.32-4,.08,.062,1.3,ink)
   }
   for(let i=0;i<4;i++){
    const x=s*(1.39+i*.98),y=2.17+(i%2)*.14
    block(scene,x,y,-4.484,.84,1.19,.064,ink)
    block(scene,x,y,-4.443,.76,1.10,.022,brass)
    block(scene,x,y,-4.424,.718,1.06,.02,i%2?0x2b3849:0xeac9a1)
    oval(scene,x+.054,y+.144,-4.39,.21,.21,.012,i%2?0xffb553:0xe55338)
    for(let j=0;j<3;j++)block(scene,x,y-.137-j*.095,-4.387,.643-j*.1,.034,.021,i%2?ivory:wine)
   }
 }
 block(scene,0,3.51,-4.6,1.56,1.45,.15,ink)
 block(scene,0,4.02,-.65,10.8,.2,8.4,0x24212a)
 block(scene,0,3.6,-4.42,10.7,.25,.25,red)
 block(scene,0,3.44,-4.4,10.7,.035,.09,0xffbd72,1.57)
 // Door swings outward, leaving a walkable opening. Cool exterior beyond it.
 block(scene,0,2,-9.1,20,8,.1,0x6d97aa,1.13)
 for(let i=0;i<9;i++){
   let x=i-4
   block(scene,x,.68,-8,.95,1.5+.77*cos(i),.17,0x365668)
   for(let j=0;j<3;j++)block(scene,x-.28+.28*j,.84,-7.89,.14,.25,.1,0xffbe71,1.4)
 }
 for(let s of [-1,1]){
  block(scene,s*.759,1.45,-4.47,.135,2.9,.25,ink)
  block(scene,s*.75,1.44,-4.328,.027,2.88,.025,brass)
 }
 block(scene,0,2.812,-4.47,1.62,.17,.24,ink)
 const door=G(-.69,0,-4.49)
 block(door,.69,1.36,0,1.38,2.72,.122,red)
 block(door,.69,1.711,.076,1.089,1.664,.043,ink)
 block(door,.69,1.711,.109,1.03,1.60,.034,0x46718e,.91)
 block(door,.69,1.711,.14,.056,1.6,.04,red)
 block(door,.69,1.803,.14,1.03,.068,.04,red)
 block(door,1.247,1.12,.109,.046,.34,.09,brass)
 // Globe lamps, plants, stems and upholstered seats.
 function lamp(x,y,z){
  rod(scene,[x,y,z],[x,4.01,z],.018,ink)
  cyl(scene,x,y+.08,z,.069,.092,.15,brass)
  cyl(scene,x,y-.06,z,.11,.271,.22,red,34)
  ring(scene,x,y-.168,z,.267,.012,brass)
  oval(scene,x,y-.18,z,.143,.125,.143,0xffcb82,1.85)
 }
 for(let s of [-1,1]){
  for(let j=0;j<3;j++)lamp(s*(j===1?1.65:3.13),j===1?2.838:2.53,-3.18+j*1.67)
 }
 lamp(0,2.61,.16)
 function plant(x,z,size){
  const g=G(x,0,z);g.scale.setScalar(size)
  cyl(g,0,.31,0,.26,.19,.62,ink);ring(g,0,.61,0,.25,.02,brass)
  for(let j=0;j<13;j++){
   const a=j*2.39,h=.7+.52*(1+sin(j*43))*.5
   const sprig=group(g,0,.57,0,a);sprig.rotation.z=.25+.6*cos(a)**2
   rod(sprig,[0,0,0],[0,h,0],.011,0x456553)
   oval(sprig,0,h*.81,0,.115,.296,.031,j%3?0x2b765d:0x659250)
  }
 }
 plant(-1.16,-3.99,1.08);plant(1.18,-3.91,.97)
 plant(-3.6,-1.08,1.15);plant(3.9,-1.03,1.36)
 const guests=[]
 function pair(x,z,lead,props){
  const table=G(x,0,z)
  shade(table,0,.003,0,.81,.618,0x55444f)
  shade(table,0,.005,0,.55,.458,0x473442)
  cyl(table,0,.045,0,.308,.345,.083,ink)
  cyl(table,0,.38,0,.065,.065,.68,brass)
  cyl(table,0,.71,0,.559,.51,.055,ink,48)
  cyl(table,0,.74,0,.567,.567,.055,walnut,56)
  ring(table,0,.733,0,.564,.009,brass)
  for(let side of [-1,1]){
   const i=side<0?0:1,yaw=-side*(PI/2-.12)
   const sx=side*.763,chair=group(table,sx,0,0,yaw)
   for(let sign of [-1,1])for(let k of [-1,1])rod(chair,[sign*.231,0,k*.214],[sign*.193,.438,k*.173],.027,ink)
   cyl(chair,0,.416,0,.286,.28,.094,red,32)
   block(chair,0,.714,-.24,.526,.636,.097,wine)
   for(let j=-3;j<=3;j++)oval(chair,j*.074,.758,-.216,.052,.354,.067,red)
   path(chair,[[-.259,.993,-.227],[-.21,1.102,-.227],[0,1.124,-.227],[.21,1.102,-.227],[.259,.99,-.227]],.018,brass)
   const actor=person(table,{...props[i],x:sx,z:0,yaw,seated:true,glass:true,hand:side,phase:guests.length*.57})
   guests.push(actor)
   cyl(chair,side*.144,.773,.501,.095,.081,.012,ivory)
   ring(chair,side*.144,.783,.501,.088,.003,brass)
   rod(chair,[side*.203,.79,.471],[side*.219,.791,.554],.005,0xc9b396)
  }
  const vase=group(table,0,.767,-.276)
  cyl(vase,0,.071,0,.038,.065,.14,0x456b69)
  for(let k=-1;k<=1;k++){
   rod(vase,[0,.13,0],[k*.066,.295-.046*abs(k),0],.005,0x559163)
   for(let i=0;i<5;i++)oval(vase,k*.066+.022*cos(i*1.256),.295-.046*abs(k)+.022*sin(i*1.256),0,.015,.015,.014,ivory)
   oval(vase,k*.066,.295-.046*abs(k),.013,.013,.013,.012,0xffb312)
  }
  if(lead){
    cyl(table,0,.778,.231,.13,.1,.016,ivory)
    for(let j=0;j<3;j++)cyl(table,.02*cos(j),.803+.027*j,.231,.065,.065,.029,0xc68042)
  }
 }
 const abs=Math.abs
 pair(0,0,true,[{long:true,shirt:0x151625,hair:0xf4b83e,skin:0xffbf93},{shirt:0xfff9ee,hair:0x221922,skin:0xb46a48}])
 pair(-2.57,-2.18,false,[{shirt:0x296b79,glasses:true,skin:0xbb754a},{long:true,hair:0x622833,shirt:0xef9843}])
 pair(2.57,-2.18,false,[{shirt:0xcb404a,hair:0x311c23,long:true},{shirt:0xa2b0cc,skin:0x935034}])
 const incoming=[{shirt:0xea8e39,hair:0x311e29,long:true},{shirt:0x2c878a,skin:0xb47352,glasses:true},{shirt:0x99426a,hair:0xf4b83e,long:true}].map((opt,i)=>person(scene,{...opt,z:-5.36-i*.84,phase:i*.94}))
 return (sec,u)=>{
  let t=u*15
  guests.forEach(({pose},i)=>{
    const talk=i===0?pulse(t,.5,.9,2.4,2.8)+pulse(t,6.24,6.55,7.36,7.73):
      i===1?pulse(t,2.86,3.11,5.2,5.6):clamp(sin(i*3.7+t*2)*2)
    const sip=i===0?pulse(t,2.89,3.97,4.78,5.89):i===1?pulse(t,5.68,6.65,7.3,8.17):pulse((i*1.72+t)%12,2,3,4,5)
    pose(t,{talk,sip,gesture:talk*(.63+.21*sin(t*5)),nod:.038*sin(t*3.7+i)+.025*clamp(sin(t*8)),
      turn:(i===0?-.29:i===1?.25:0)*pulse(t,0,.8,7.49,8.1)+(i===0?.55:i===1?-.55:0)*pulse(t,8.57,9.53,13.28,14.24)})
  })
  door.rotation.y=1.67*pulse(t,7.48,8.65,12.41,13.84)
  incoming.forEach(({root,pose},i)=>{
   const dt=t-8.29-.82*i
   const dist=clamp(dt/3.81),s=dist<.81?dist: .81+.19*(1-(1-dist)/.19*(1-dist)/.19)*.5+.095*beat(dist,.81,1)
   const walk=pulse(dt,0,.23,3.27,3.82)
   const lane=[-1,1,0][i],offset=lane*.93*beat(dist,.32,.91)
   root.position.set(offset,0,-5.42+s*(i===2?3.04:3.94))
   root.rotation.y=lane*.54*pulse(dist,.22,.48,.73,1)
   pose(t,{walking:walk,step:dist*PI*8,turn:lane*.24*sin(t*2),gesture:0})
  })
  if(t<2.86)look(cam,.5-t*.19,2.23-t*.14,5.07-t*.58,0,1.13,-.91+.23*t,38)
  else if(t<5.78)look(cam,1.12+(t-3)*.07,1.38,1.39,-.59,1.23,0,28)
  else if(t<8.25)look(cam,-1.19,1.36,1.37-(t-6)*.08,.55,1.21,0,28)
  else if(t<12.69)look(cam,.39-.144*(t-8.25),1.57,.03+(t-8.25)*.147,0,1.19,-3.52,46)
  else look(cam,-.36+(t-12.69)*.26,1.82+(t-12.69)*.26,3.68+(t-12.69)*.73,0,1.19,-1.22,40)
 }
}
