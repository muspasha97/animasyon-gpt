import {test} from "node:test"
import assert from "node:assert/strict"
import {readFileSync} from "node:fs"
import {parse,sample,direct,validateScene} from "./director.mjs"
import worker,{Studio} from "./worker.mjs"
import {vector,local,design} from "./plan.mjs"
import {verify} from "./oidc.mjs"
const origin="https://kare-telegram-hibrit.test.workers.dev"
const vectorSample=JSON.parse(readFileSync(new URL("./ornek.json",import.meta.url)))
const sha="a".repeat(40)
class Store extends Map{
  put(k,v){if(typeof k==="string")this.set(k,v);else for(let key in k)this.set(key,k[key])}
  delete(k){if(Array.isArray(k))k.forEach(x=>super.delete(x));else super.delete(k)}
  setAlarm(t){this.alarm=t}
}
function studio(){
  const db=new Store()
  const bot=new Studio({storage:db},{TELEGRAM_BOT_TOKEN:"fake",KARE_GITHUB_TOKEN:"fake",KURULUM_KODU:"x".repeat(25)})
  const log=[]
  bot.telegram=async(method,data)=>{
    log.push([method,data])
    if(method==="getMe")return {username:"KareTestBot",id:100}
    if(method==="getWebhookInfo")return {url:""}
    return {}
  }
  bot.github=async(path,opt)=>{log.push([path,opt]);return Response.json({commit:{sha}})}
  db.put({origin,hook:"test"})
  let n=0
  const push=(id,text,action,secret="test",type="private")=>{
    const message={text,from:{id},chat:{type,id}}
    const event=action?{callback_query:{from:{id},message,data:action}}:{message}
    return bot.fetch(new Request(origin+"/hook",{method:"POST",headers:{"X-Telegram-Bot-Api-Secret-Token":secret},
      body:JSON.stringify({...event,update_id:++n})}))
  }
  return {bot,db,log,push}
}
test("normalleştirme ve sınırlar",()=>{
  assert.equal(local("3 sn gece mavi araba sola | 2 sn kırmızı top").story,"3 sn mavi araba gece sola\n2 sn kırmızı top")
  assert.equal(local("gizli 123456 tramvay").story,"4 sn tramvay")
  assert.equal(local("2 sn 8 domino").story,"2 sn 8 domino")
  assert.equal(local("/film 12").index,12)
  assert.deepEqual(local("/kopek"),{type:"puppy"})
  for(const s of ["X","/film 14","1 sn araba","12 sn top|12 sn balon|2 sn araba","400 domino"])assert.throws(()=>local(s))
})
test("yeni çizimde yalnızca veri kabul edilir",async()=>{
  const p=await design({run:async()=>({response:{...vectorSample,cmd:"unexpected"}})},"yelkenli")
  assert.deepEqual(p,vectorSample)
  assert.throws(()=>vector({...vectorSample,layers:[{...vectorSample.layers[1],shape:"exec"}]}))
  assert.throws(()=>vector({...vectorSample,seconds:120}))
})
test("eşleşme, kullanıcı ayrımı, onay ve mükerrer tıklama",async()=>{
  const {bot,db,log,push}=studio()
  await bot.setup(new Request(origin+"/kur",{method:"POST",body:"karetestbot"}),origin)
  await push(6,"/start wrong")
  assert.equal(db.get("owner"),undefined)
  await push(7,"/start "+db.get("pair").pin)
  assert.equal(db.get("owner"),7)
  await push(8,"tramvay")
  await push(7,"tramvay",null,"test","group")
  assert.equal((await push(7,"tramvay",null,"bad")).status,403)
  assert.equal(db.get("draft"),undefined)
  await push(7,"gizli cümle ve kırmızı tramvay")
  const ok="ok:"+db.get("draft").id
  await push(7,"",ok)
  await push(7,"",ok)
  await bot.alarm()
  const commits=log.filter(x=>x[1]?.method==="PUT")
  assert.equal(commits.length,1)
  const body=JSON.parse(commits[0][1].body)
  assert.equal(body.branch,"telegram-hibrit")
  assert.deepEqual(JSON.parse(Buffer.from(body.content,"base64").toString()),{origin,plan:{...sample,world:"rail"}})
  assert.equal(db.get("busy").sha,sha)
  assert.equal((await bot.fetch(new Request(origin+"/video",{method:"POST"}))).status,403)
})
test("yanlış bot veya eski webhook korunur",async()=>{
  const {bot,db}=studio()
  const req=()=>new Request(origin+"/kur",{method:"POST",body:"karetestbot"})
  bot.telegram=async method=>method==="getMe"?{username:"KareTestBot",id:20}:{url:"https://example.org/eski"}
  await bot.setup(req(),origin)
  assert.equal(db.get("pair"),undefined)
  const r=await worker.fetch(new Request(origin+"/kur",{method:"POST",body:"",headers:{Origin:"https://example.org"}}),bot.env)
  assert.equal(r.status,403)
})
test("fotoğraf varsayılan olarak kapalı",async()=>{
  const {bot,db,log}=studio()
  await bot.message({photo:[{file_id:"foto"}],caption:"göz kırp"},null,origin)
  assert.equal(db.get("draft"),undefined)
  assert.match(log.at(-1)[1].text,/kapalı/)
})
test("OIDC doğru iş ve commit için geçerli",async()=>{
  const alg={name:"RSASSA-PKCS1-v1_5",hash:"SHA-256"}
  const keys=await crypto.subtle.generateKey({...alg,modulusLength:2048,publicExponent:new Uint8Array([1,0,1])},true,["sign","verify"])
  const pub=await crypto.subtle.exportKey("jwk",keys.publicKey)
  const load=async(url,init)=>{assert.equal(init.redirect,"manual");return Response.json({keys:[{...pub,kid:"test"}]})}
  const enc=v=>Buffer.from(JSON.stringify(v)).toString("base64url")
  const repository="muspasha97/animasyon-gpt",ref="refs/heads/telegram-hibrit"
  const s=enc({alg:"RS256",kid:"test"})+"."+enc({iss:"https://token.actions.githubusercontent.com",aud:origin,
    repository,ref,sha,event_name:"push",repository_id:"1500045767",nbf:Date.now()/1000-1,exp:Date.now()/1000+200,
    workflow_ref:repository+"/.github/workflows/kare-bot.yml@"+ref})
  const token="Bearer "+s+"."+Buffer.from(await crypto.subtle.sign(alg,keys.privateKey,Buffer.from(s))).toString("base64url")
  assert(await verify(token,origin,sha,load))
  assert(!await verify(token,origin,"bad",load))
  assert(!await verify(token,origin+"/other",sha,load))
  const {bot,db,log}=studio()
  db.put({owner:22,busy:{sha,until:Date.now()+90000}})
  const real=globalThis.fetch
  globalThis.fetch=load
  try{
    const post=()=>bot.fetch(new Request(origin+"/video",{method:"POST",headers:{Authorization:token},
        body:new Blob(["0000ftyp"+"0".repeat(120)],{type:"video/mp4"})}))
    assert.equal((await post()).status,200)
    assert.equal((await post()).status,403)
    assert.equal(log.filter(x=>x[0]==="sendVideo").length,1)
    assert.equal(log[0][1].get("chat_id"),"22")
    assert.equal(log[0][1].get("video").name,"kare.mp4")
  }finally{globalThis.fetch=real}
})

test("kurulum formu kendi alanından gelen POST isteğini kabul eder",async()=>{
  const {bot,db}=studio()
  bot.env.STUDIO={getByName:()=>bot}
  const send=(body,source=origin,extra={})=>worker.fetch(new Request(origin+"/kur",{
    method:"POST",headers:{Origin:source,...extra},body
  }),bot.env)
  const form=new URLSearchParams({name:"@KareTestBot",code:bot.env.KURULUM_KODU})
  const home=await worker.fetch(new Request(origin),bot.env)
  assert.equal(home.headers.get("Referrer-Policy"),"same-origin")
  assert.match(await home.text(),/Kurulum · v5/)
  for(const source of ["null","https://example.com"]){
    const r=await send(form,source)
    assert.equal(r.status,403)
    assert.match(await r.text(),/kaynağı doğrulanamadı/)
  }
  const wrong=await send(new URLSearchParams({name:"@KareTestBot",code:"wrong"}))
  assert.equal(wrong.status,403)
  assert.match(await wrong.text(),/kodu eşleşmedi/)
  const big=await send(new URLSearchParams({name:"a".repeat(2100),code:bot.env.KURULUM_KODU}))
  assert.equal(big.status,400)
  assert.equal(db.get("pair"),undefined)
  for(const headers of [{},{"Content-Length":String(form.toString().length)}]){
    const r=await send(form,origin,headers)
    assert.equal(r.status,200)
    const html=await r.text()
    assert.ok(html.includes("https://t.me/karetestbot?start="+db.get("pair").pin))
    assert.ok(!html.includes(bot.env.KURULUM_KODU))
  }
})

test("BotFather bağlantısı karşılaştırılır, hatalı ad webhook değiştirmez",async()=>{
  for(const name of ["https://web.telegram.org/k/#@KareTestBot","https://web.telegram.org/a/#%40KareTestBot","https://t.me/KareTestBot","t.me/karetestbot/","\u200e@KareTestBot","KareTestBot","https://t.me/KareTestBot?start=x",
    "Kare Atölyesi","@eski_bot","https://t.me.evil.example/KareTestBot","https://t.me/KareTestBot/demo"]){
    const {bot,db,log}=studio()
    bot.env.STUDIO={getByName:()=>bot}
    const r=await worker.fetch(new Request(origin+"/kur",{method:"POST",headers:{Origin:origin},
      body:new URLSearchParams({name,code:bot.env.KURULUM_KODU})}),bot.env)
    const html=await r.text()
    if(["Kare Atölyesi","@eski_bot","https://t.me.evil.example/KareTestBot","https://t.me/KareTestBot/demo"].includes(name)){
      assert.equal(r.status,400)
      assert.match(html,/@KareTestBot/)
      assert.deepEqual(log.map(x=>x[0]),["getMe"])
      assert.equal(db.get("pair"),undefined)
    }else{
      assert.equal(r.status,200)
      assert.ok(html.includes("https://t.me/karetestbot?start="+db.get("pair").pin))
    }
  }
})

test("Telegram bağlantısında kopyalama boşlukları temizlenir ve hata ekranı sırları göstermez",async t=>{
  const fake="12345:"+"A".repeat(35)
  const run=async(token,respond)=>{
    const {bot,log}=studio()
    bot.env.TELEGRAM_BOT_TOKEN=token
    delete bot.telegram
    const original=globalThis.fetch
    const calls=[]
    try {
      globalThis.fetch=async (url,init)=>{
        assert.equal(init.redirect,"manual")
        assert.ok(url.startsWith("https://api.telegram.org/bot"+fake+"/"))
        calls.push(url.split("/").pop())
        return respond(calls.at(-1))
      }
      const r=await bot.setup(new Request(origin+"/kur",{method:"POST",body:"karetestbot"}),origin)
      const html=await r.text()
      assert.ok(!html.includes(fake) && !html.includes("api.telegram.org") && !html.includes("private-message"))
      return {html,calls,log}
    }finally{globalThis.fetch=original}
  }
  const good=m=>Response.json({ok:true,result:m==="getMe"?{id:100,username:"KareTestBot"}:m==="getWebhookInfo"?{url:""}:true})
  const ok=await run("  \u200b"+fake+"\n",good)
  assert.deepEqual(ok.calls,["getMe","getWebhookInfo","setWebhook"])
  assert.match(ok.html,/Son bir adım/)
  const invalid=await run("invalid",good)
  assert.match(invalid.html,/getMe · FORMAT/)
  assert.equal(invalid.calls.length,0)
  for(const [step,status] of [["getMe",401],["getMe",404],["getWebhookInfo",429],["setWebhook",400],["getMe",502]]){
    const result=await run(fake,m=>m===step?Response.json({ok:false,error_code:status,description:"private-message"+fake},{status}):good(m))
    assert.ok(result.html.includes(step+" · "+status))
    assert.equal(result.calls.at(-1),step)
  }
  const redirected=await run(fake,()=>Response.redirect("https://example.org",302))
  assert.match(redirected.html,/getMe · REDIRECT/)
  assert.equal(redirected.calls.length,1)
  const offline=await run(fake,()=>{throw new Error("private-message"+fake)})
  assert.match(offline.html,/getMe · NETWORK/)
})
test("Sohbetle 3B düzenleme, eski düğme, son plan ve iptal",async()=>{
  const {bot,db,push,log}=studio()
  db.put("owner",71)
  await push(71,"Kapadokya’da 18 saniyelik kırmızı balon")
  const first=db.get("draft")
  assert.equal(first.plan.seconds,18)
  await push(71,"Şimdi gece olsun kamerayı yaklaştır mavi yap")
  const edited=db.get("draft")
  assert.deepEqual(edited.plan,{...sample,seconds:18,light:"night",lens:"close",paint:"blue"})
  await push(71,"","ok:"+first.id)
  assert(!db.get("task"))
  await push(71,"","ok:"+edited.id)
  await bot.alarm()
  assert.equal(log.filter(r=>r[1]?.method==="PUT").length,1)
  db.get("busy").until-=181000
  await bot.alarm()
  assert.match(db.get("busy").status,/serbest/)
  await push(71,"/serbest")
  await push(71,"geniş açı")
  assert.equal(db.get("draft").plan.lens,"wide")
  await push(71,"/sifirla")
  assert(!db.has("last")&&!db.has("draft"))
  await push(71,"/test")
  assert.equal(db.get("draft").plan.seconds,5)
  await push(71,"/klasik 3 sn kırmızı tramvay")
  assert.equal(db.get("draft").plan.type,"studio")
})
test("Ücretli çağrı anahtar olsa bile kendiliğinden başlamaz",async()=>{
  const {bot,db,push,log}=studio()
  db.put("owner",1)
  bot.env.OPENAI_API_KEY="fake"
  await push(1,"/astra bir sahne")
  assert.match(log.at(-1)[1].text,/kapalı/)
  assert(!db.has("task"))
  await push(1,"Kek üstünde mumların dansı")
  assert(!db.has("task")&&!db.has("draft"))
  assert.match(log.at(-1)[1].text,/başlatmadım/)
  await push(1,"/kafe")
  assert.deepEqual(db.get("draft").plan,{type:"cafe",seconds:15})
  await push(1,"Sarışın siyah giyinmiş bir kız ve esmer beyaz giyinmiş bir erkek siyah gri kırmızı bir kafede çay içiyorlar kafede altı kişi var ve üç kişi yeni giriyor")
  assert.equal(db.get("draft").plan.type,"cafe")
  await push(1,"bir kadın tramvaya binsin")
  assert(!db.has("draft"))
  assert.equal(parse("20 saniye mavi araba").world,"road")
  assert.equal(parse("İstanbul Boğazı'nda gün batımında vapur").light,"sunset")
  for(const bad of [{world:"stage"},{objects:[{shape:"script"}]},{seconds:30},{lens:"__proto__"}])assert.throws(()=>validateScene({...sample,...bad}))
})
test("Astra onay, özel metin, altı kare, düzeltme, tekrar koruması",async()=>{
  const {bot,db,push,log}=studio()
  db.put("owner",1)
  Object.assign(bot.env,{OPENAI_API_KEY:"mock",ASTRA_ENABLED:"yes"})
  const real=globalThis.fetch
  const events=[]
  globalThis.fetch=async(url,o)=>{
    assert.equal(url,"https://api.openai.com/v1/responses")
    const b=JSON.parse(o.body)
    assert.equal(b.store,false)
    assert.equal(b.model,"gpt-6.3-astra")
    const content=b.input[0].content
    assert.match(content[0].text,/gizli/)
    events.push(content.length-1)
    const answer=events.length<3?{decision:"replace",code:"module.exports=()=>{}"}:{decision:"accept",code:""}
    return Response.json({status:"completed",output:[{content:[{type:"output_text",text:JSON.stringify(answer)}]}]})
  }
  try{
    await push(1,"gizli bir kafe ve tramvay")
    await push(1,"Şimdi daha yakın olsun")
    assert.equal(db.get("draft").plan.type,"astra")
    assert.match(log.at(-1)[1].text,/Ücretli/)
    assert(!db.has("task"))
    await push(1,"","ok:"+db.get("draft").id)
    await bot.alarm()
    assert.equal(events.length,0)
    const commit=log.find(r=>r[1]?.method==="PUT")
    assert.deepEqual(JSON.parse(Buffer.from(JSON.parse(commit[1].body).content,"base64").toString()),{origin,plan:{type:"astra",seconds:15}})
    const request=(stage,images=[])=>{
      const body=JSON.stringify({stage,images})
      return new Request(origin+"/direction",{method:"POST",body})
    }
    const step=(stage,images)=>bot.direction(request(stage,images),db.get("busy"))
    assert.equal((await bot.fetch(request("write"))).status,403)
    const huge=new Request(origin+"/direction",{method:"POST",body:JSON.stringify({stage:"write",pad:"x".repeat(1200000)})})
    assert.equal((await bot.direction(huge,db.get("busy"))).status,403)
    assert.equal((await step("write")).status,200)
    assert.equal((await step("write")).status,403)
    assert.equal((await step("review")).status,403)
    const images=Array(6).fill("/9j/AA==")
    assert.equal((await step("review",images)).status,200)
    assert.equal((await step("verify",images)).status,200)
    assert.equal((await step("verify",images)).status,403)
    assert.equal(db.get("busy").stage,"accepted")
    assert.deepEqual(events,[0,6,6])
  }finally{globalThis.fetch=real}
})
