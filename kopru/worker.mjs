import {parse, norm, direct, summary, astraEnabled} from "./director.mjs"
import {local, films, design, describe} from "./plan.mjs"
import {diagnose} from "./oidc.mjs"

const repo="muspasha97/animasyon-gpt", branch="telegram-hibrit"
const api="https://api.github.com/repos/"+repo
const random=()=>crypto.randomUUID().replaceAll("-","")
const reply=(body="ok",status=200)=>new Response(body,{status,headers:{"Cache-Control":"no-store"}})
const no=()=>reply("Kapalı",403)
const help=["Kare Atölyesi • 3B sinema","",
"Bir sahne yaz. Sonra mesajla düzenle ve taslağı onayla.",
"15 sn Kapadokya’da kırmızı balon",
"Boğaz’da gün batımında vapur",
"Gece olsun, kamerayı yaklaştır",
"Astra açıksa serbest metinler için ayrıca ücretli onay istenir.","",
"/kafe   15 sn • Çay molası • ücretsiz örnek",
"/test   5 sn balon denemesi",
"/durum   Son işlem ve motor",
"/tekrar   Son sahneyi aç",
"/sifirla   Sahneyi unut",
"/iptal   Bekleyen taslağı sil",
"/klasik 3 sn tramvay   Önceki motor",
"/kopek   Çiçekçinin Çırağı",
"/arsiv   Hazır filmler",
"/yeni   2B çizim için ardından bir konu yaz"].join("\n")
const originOK = /^https:\/\/kare-telegram-hibrit\.[a-z0-9-]+\.workers\.dev$/
// no-referrer makes a browser's form POST send Origin: null, even on our own site.
const headers = {"Content-Type":"text/html; charset=utf-8","Cache-Control":"no-store","Referrer-Policy":"same-origin",
  "Content-Security-Policy":"default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'"}
function page(content,status=200) {
  return new Response(`<!doctype html><html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Kare Atölyesi</title>
<style>body{background:#132438;color:#f7f4ec;font:17px/1.5 system-ui;margin:12vh auto;padding:0 24px;max-width:420px}b,a{color:#ffbc82}input,button{display:block;box-sizing:border-box;width:100%;padding:14px 16px;margin:6px 0 18px;font:inherit;border:0;border-radius:8px}button{background:#ffbc82;color:#132438;font-weight:700;cursor:pointer}h1{letter-spacing:-.04em;line-height:1.1}</style><b>KARE ATÖLYESİ　/　TELEGRAM</b>${content}</html>`,{headers,status})
}
function problem(message,status=403){
  return page('<h1>Eşleştirme tamamlanamadı</h1><p>'+message+'</p><a href="/">Kurulum ekranına dön</a>',status)
}
async function setupFields(req){
  if(!req.body || Number(req.headers.get("content-length"))>2048 ||
    req.headers.get("content-type")?.split(";")[0].trim().toLowerCase()!=="application/x-www-form-urlencoded")return null
  const data=new Uint8Array(2048)
  let used=0
  for await(const chunk of req.body){
    if(used+chunk.byteLength>data.length)return null
    data.set(chunk,used)
    used+=chunk.byteLength
  }
  return new URLSearchParams(new TextDecoder().decode(data.subarray(0,used)))
}
function same(a,b){
  if(!a || !b || typeof a!=="string" || typeof b!=="string" || a.length!==b.length)return false
  let diff=0
  for(let i=0;i<a.length;i++)diff|=a.charCodeAt(i)^b.charCodeAt(i)
  return diff===0
}
function botName(value){
  // Extract the public handle only. Never request an address pasted into the form.
  const s=value.replace(/[\u200b-\u200f\u2066-\u2069\ufeff]/g,"").trim()
  const web=s.match(/^https:\/\/web\.telegram\.org\/(?:[ak]\/?)?#(?:@|%40)([a-z0-9_]{1,32})$/i)
  if(web)return web[1].toLowerCase()
  const match=s.match(/^(?:(?:https?:\/\/)?(?:t\.me|telegram\.me)\/)?@?([a-z0-9_]{1,32})\/?(?:[?#].*)?$/i)
  return match ? match[1].toLowerCase() : ""
}
const setupForm=`<h1>Yeni botu bağla</h1><p>Yeni botun @kullanıcı_adını, t.me veya Telegram Web bağlantısını gir. Token’ları yalnızca Cloudflare ayarlarına yaz.</p>
<form method="post" action="/kur" autocomplete="off">
<label>Botun kullanıcı adı veya bağlantısı<input name="name" required placeholder="https://t.me/yeni_bot" autocapitalize="none" autocorrect="off" spellcheck="false" maxlength="256"></label>
<label>Kurulum kodu<input name="code" required type="password" minlength="20" maxlength="128"></label>
<button>Telegram ile eşleştir</button></form><small>Kurulum · v5</small>`

// Never include request URLs, credentials or raw upstream errors in diagnostics.
class TelegramError extends Error {
  constructor(code){super("Telegram");this.code=code}
}
function botToken(env){
  const token=String(env.TELEGRAM_BOT_TOKEN||"").replace(/[\s\u200b-\u200f\u2066-\u2069\ufeff]/g,"")
  if(!/^[0-9]+:[a-zA-Z0-9_-]{20,}$/.test(token))throw new TelegramError("FORMAT")
  return token
}
function telegramProblem(step,error){
  const code=error instanceof TelegramError?error.code:"NETWORK"
  const label="<b>"+step+" · "+code+"</b><br>"
  if(code==="REDIRECT")return problem(label+"Telegram isteği başka bir adrese yönlendirildi. Güvenlik için yönlendirme izlenmedi.",502)
  if(code==="FORMAT")return problem(label+"TELEGRAM_BOT_TOKEN biçimi hatalı. BotFather’ın verdiği rakamla başlayan anahtarın tamamını Cloudflare’a tek başına yapıştır. Başına bot ekleme.",400)
  if(code===401 || code===404)return problem(label+"Telegram bu isteği kabul etmedi. Yeni botun güncel token’ını BotFather’dan tekrar kopyalayıp TELEGRAM_BOT_TOKEN alanına kaydet ve Deploy seç.",400)
  if(code===429)return problem(label+"Telegram istekleri geçici olarak sınırladı. Birkaç dakika sonra tekrar dene.",429)
  if(step==="setWebhook" && code===400)return problem(label+"Telegram bağlantı adresini kabul etmedi. Worker’ın herkese açık workers.dev adresini ve erişim ayarlarını kontrol et.",400)
  if(code==="NETWORK" || code==="RESPONSE" || code>=500)return problem(label+"Telegram’a ulaşılamadı veya beklenen yanıt alınamadı. Biraz sonra yeniden dene. Şimdilik token’ı değiştirme.",502)
  return problem(label+"Telegram isteği tamamlanamadı. Yardım için yalnızca yukarıdaki işlem adını ve hata kodunu paylaş.",400)
}

export default {
  async fetch(req,env) {
    const url=new URL(req.url)
    if(!originOK.test(url.origin))return no()
    if(req.method==="GET" && (url.pathname==="/" || url.pathname==="/kur"))return page(setupForm)
    if(!env.TELEGRAM_BOT_TOKEN || !env.KARE_GITHUB_TOKEN)return reply("Cloudflare gizli ayarlarını tamamla.",503)
    if(url.pathname==="/kur"){
      if(req.method!=="POST" || req.headers.get("Origin")!==url.origin)
        return problem("Formun kaynağı doğrulanamadı. Kurulum ekranını yeniden açıp tekrar dene.")
      if(typeof env.KURULUM_KODU!=="string" || env.KURULUM_KODU.length<20 || env.KURULUM_KODU.length>128)
        return problem("Kurulum devre dışı. Cloudflare’da KURULUM_KODU değerini kontrol et. 20–128 karakter gerekli.")
      const form=await setupFields(req)
      if(!form)return problem("Form okunamadı. Bilgileri kurulum ekranından tekrar gönder.",400)
      if(!same(form.get("code"),env.KURULUM_KODU))return problem("Kurulum kodu eşleşmedi. Başında veya sonunda boşluk olup olmadığını kontrol et.")
      req=new Request(url,{method:"POST",body:botName(form.get("name")||"")})
    } else if(!(["/hook","/video","/error","/probe","/direction"].includes(url.pathname) && req.method==="POST") &&
        !(url.pathname==="/image.jpg" && req.method==="GET"))return no()
    try {return await env.STUDIO.getByName("kare-v1").fetch(req)}
    catch {return reply("Bağlantı kurulamadı.",503)}
  }
}

export class Studio {
  constructor(ctx,env){this.ctx=ctx;this.db=ctx.storage;this.env=env}
  async telegram(method,body={}){
    const form=body instanceof FormData
    const result=await fetch("https://api.telegram.org/bot"+botToken(this.env)+"/"+method,{
      method:"POST",redirect:"manual",headers:form?{}:{"Content-Type":"application/json"},
      body:form?body:JSON.stringify(body)})
    if(result.status>=300 && result.status<400)throw new TelegramError("REDIRECT")
    const data=await result.json().catch(()=>null)
    if(!result.ok || !data?.ok){
      const code=Number.isInteger(data?.error_code)?data.error_code:result.status
      throw new TelegramError(code>=400 && code<=599?code:"RESPONSE")
    }
    return data.result
  }
  async say(text,extra={}){
    return this.telegram("sendMessage",{chat_id:await this.db.get("owner"),text,...extra})
  }
  async github(path,opts={}){
    return fetch(api+path,{...opts,redirect:"manual",headers:{Authorization:"Bearer "+this.env.KARE_GITHUB_TOKEN,
      "User-Agent":"kare-telegram","Accept":"application/vnd.github+json","Content-Type":"application/json"}})
  }
  async setup(req,origin){
    const name=await req.text()
    let me,hook
    try {
      me=await this.telegram("getMe")
      if(typeof me.username!=="string" || !/^[a-z0-9_]{1,32}$/i.test(me.username))
        return problem("Telegram botun kullanıcı adını doğrulayamadı. BotFather’daki yeni botu kontrol et.")
      if(me.username.toLowerCase()!==name)
        return problem("Cloudflare’daki token <b>@"+me.username+"</b> adlı bota ait. Bu yeni botunsa kurulum ekranına dönüp bu kullanıcı adını gir. Eski botunsa TELEGRAM_BOT_TOKEN ayarını düzelt. Bağlantı değiştirilmedi.",400)
      hook=await this.telegram("getWebhookInfo")
    } catch(error){return telegramProblem(me?"getWebhookInfo":"getMe",error)}
    if(typeof hook?.url!=="string")return telegramProblem("getWebhookInfo",new TelegramError("RESPONSE"))
    if(hook.url && hook.url!==origin+"/hook")return page("<p>Bu bot başka bir adrese bağlı. Yeni bir bot seç.</p>")
    const existing=await this.db.get("bot")
    if(existing && existing!==me.id)return problem("Bu Worker başka bir botla eşleştirilmiş. Mevcut bağlantı korundu.")
    let check
    try {check=await this.github("/contents/.github/workflows/kare-bot.yml?ref="+branch)}
    catch {return problem("GitHub bağlantısı kurulamadı. Telegram botu doğrulandı.",502)}
    if(!check.ok)return problem("GitHub · "+check.status+" — Telegram botu doğrulandı. GitHub dalını ve erişim anahtarını kontrol et.",400)
    const secret=(await this.db.get("hook"))||random()+random()
    await this.db.put({hook:secret,origin,bot:me.id})
    try{
      await this.telegram("setWebhook",{url:origin+"/hook",secret_token:secret,allowed_updates:["message","callback_query"],max_connections:1})
    }catch(error){return telegramProblem("setWebhook",error)}
    if(await this.db.get("owner"))return page("<p>Bağlantı yenilendi. Mevcut kullanıcı korunuyor.</p>")
    const pin=random()
    await this.db.put("pair",{pin,until:Date.now()+600000})
    return page(`<h1>Son bir adım</h1><p>Bu bağlantı 10 dakika geçerli. Paylaşma. Kendi hesabında aç ve Başlat’a bas.</p><a href="https://t.me/${name}?start=${pin}">Telegram’da @${name} botunu aç →</a>`)
  }
  async fetch(req){
    const {origin,pathname}=new URL(req.url)
    if(pathname==="/kur")return this.setup(req,origin)
    if(origin!==await this.db.get("origin"))return no()
    if(pathname==="/video" || pathname==="/error" || pathname==="/probe" || pathname==="/direction")return this.delivery(req,origin,pathname)
    if(pathname==="/image.jpg")return this.image(req)
    if(!same(req.headers.get("X-Telegram-Bot-Api-Secret-Token"),await this.db.get("hook")))return no()
    const u=await req.json(),cb=u.callback_query,m=cb?.message||u.message
    const uid=(cb||m)?.from?.id
    if(m?.chat?.type!=="private" || !uid || m.chat.id!==uid || !Number.isSafeInteger(u.update_id))return reply()
    const owner=await this.db.get("owner")
    if(!owner){
      const pair=await this.db.get("pair")
      if(!cb && pair?.until>Date.now() && same(m.text,"/start "+pair.pin)){
        await this.db.put("owner",uid)
        await this.db.delete("pair")
        await this.say("Eşleşme tamamlandı.\n\n"+help)
      }
      return reply()
    }
    if(uid!==owner)return reply()
    const seen=await this.db.get("seen")||[]
    if(seen.includes(u.update_id))return reply()
    await this.db.put("seen",[u.update_id,...seen.slice(0,63)])
    try {
      if(cb)await this.telegram("answerCallbackQuery",{callback_query_id:cb.id}).catch(()=>{})
      await this.message(m,cb?.data,origin)
    } catch {await this.say("İşlem tamamlanamadı. /durum ile kontrol et.").catch(()=>{})}
    return reply()
  }
  async preview(plan,photo=null,source=""){
    const id=random()
    if(plan?.world==="stage"||plan?.objects?.length)return this.say("Bu eski taslak kaldırıldı. Yeni bir sahne yaz.")
    const astra=plan?.type==="astra"
    if(astra&&!astraEnabled(this.env))return this.say("Astra kapalı. /kafe ile hazır filmi dene.")
    await this.db.put("draft",{id,plan,photo,until:Date.now()+600000})
    await this.db.setAlarm(Date.now()+601000)
    const text=astra?"GPT-6.3 Astra • "+plan.seconds+" sn\n"+plan.brief+"\n\nÜcretli API • En fazla 3 istek. Onaylarsan metin ve önizlemeler OpenAI’a gönderilir. Kod GitHub Actions’ta işlenir. Herkese açık kayıtta yalnızca tür, süre ve Worker adresi bulunur. Başarısız denemeler de ücretli olabilir.":
      photo?"5 sn • 720p • tahmini 0,50 USD\nGörsel ve açıklama Cloudflare üzerinden Alibaba Wan’a gider. Tek kullanımlık iş için geçici görsel bağlantısı açılır. GitHub’a gitmez. Ücret oluşabilir.":
      (plan.type==="cafe"?"Çay molası • Hazır 3B film • 15 sn\nAltı müşteri, çay içen çift ve kapıdan giren üç kişi. Müzik ve jestler, sesli diyalog yok. Astra kullanılmaz.":plan.type==="cinema"?summary(plan)+"\n"+source:describe(plan))+"\n\nOnaylarsan çizim verisi ve Worker adresi herkese açık GitHub dalına kaydedilir. Mesajın aslı ve sohbet kimliğin eklenmez."
    await this.say(text,{reply_markup:{inline_keyboard:[[{text:astra?"Ücretli Astra ile üret":photo?"Ücretli üret • 0,50 $":"Yayımla ve üret",callback_data:"ok:"+id},{text:"Vazgeç",callback_data:"no:"+id}]]}})
  }
  async message(m,action,origin){
    const text=(m.text||"").trim(),now=Date.now()
    let busy=await this.db.get("busy")
    if(busy && busy.until<=now){await this.db.delete("busy");busy=null}
    if(!action && text==="/durum"){
      const draft=await this.db.get("draft")
      const state=busy?.status || (draft?.until>now?"Taslak onay bekliyor.":await this.db.get("status")) || "Hazır."
      return this.say("Kare • 3B v3.1 · "+(astraEnabled(this.env)?"Astra açık":"Astra kapalı")+"\n"+state)
    }
    if(!action && text==="/serbest" && busy?.sha && !busy.sending && now>=busy.until-42*60000){
      await this.finish("Bekleme kaldırıldı. GitHub işi durmayabilir, eski sonuç iletilmez. /tekrar ile yeniden dene.")
      return
    }
    if(busy)return this.say(busy.status+"\nBitince tekrar dene.")
    if(action){
      const d=await this.db.get("draft")
      if(!d || d.until<=now || ![ "ok:"+d.id,"no:"+d.id ].includes(action))return this.say("Taslak artık geçerli değil.")
      await this.db.delete("draft")
      if(action.startsWith("no:"))return this.say("Taslak silindi.")
      if(d.plan?.world==="stage"||d.plan?.objects?.length)return this.say("Eski taslak kaldırıldı. Yeni bir sahne yaz.")
      if(d.plan?.type==="astra"&&!astraEnabled(this.env))return this.say("Astra kapalı.")
      if(d.photo)return this.queue("photo",d.photo)
      await this.db.put("last",{plan:d.plan,until:now+86400000})
      return this.queue("commit",{plan:d.plan,id:d.id,origin})
    }
    if(text==="/sifirla"){await this.db.delete(["draft","last"]);return this.say("Sahne sıfırlandı. Yeni bir konu yaz.")}
    if(text==="/iptal"){await this.db.delete("draft");return this.say("Bekleyen taslak silindi.")}
    if(text==="/arsiv")return this.say(films.map((f,i)=>"/film "+(i+1)+" • "+f).join("\n"))
    if(m.video||m.animation||m.document)return this.say("Bu sürüm metinden film üretir. Video dosyası işlenmedi. /kafe ile dene.")
    if(m.photo?.length){
      if(this.env.WAN_ENABLED!=="yes")return this.say("Fotoğraftan video ücretli ve şu an kapalı. Görsel işlenmedi.")
      const prompt=m.caption?.trim()
      if(!prompt || prompt.length>600)return this.say("Fotoğrafa en fazla 600 karakterle bir hareket açıklaması ekle.")
      return this.preview(null,{file:m.photo.at(-1).file_id,prompt})
    }
    if(!text || ["/start","/help","/yardim"].includes(text))return this.say(help)
    if(text.length>1200)return this.say("En fazla 1200 karakter kullan.")
    const draft=await this.db.get("draft"),last=await this.db.get("last")
    const prior=draft?.until>now?draft.plan:last?.until>now?last.plan:null
    const prev=prior?.type==="cinema"&&prior.world!=="stage"&&!prior.objects?.length?prior:null
    if(text==="/tekrar")return prior?this.preview(prior):this.say("Önce bir konu yaz.")
    if(/(?:github_pat_|sk-[a-z0-9_-]{12,}|\d{7,}:[a-z0-9_-]{16,})/i.test(text))return this.say("Anahtar gibi görünen metin işlenmedi.")
    if(text==="/yeni")return this.say("2B taslak için /yeni yazıp bir konu ekle. 3B için doğrudan konuyu yaz.")
    if(text.startsWith("/yeni "))return this.planAI("ai",text.slice(6))
    if(/^\/(film|kopek|kelebek|klasik)\b/.test(text)){
      try{return this.preview(local(text.replace(/^\/klasik\s+/,"")))}
      catch{return this.say("Komut veya süre geçersiz. Örnek /klasik 4 sn 12 domino")}
    }
    if(text==="/kafe")return this.preview({type:"cafe",seconds:15})
    if(/^\/(test|ornek)$/.test(text))return this.preview(parse(text),null,"Yerleşik Three.js")
    if(text.startsWith("/")&&!/^\/(3d|astra)( |$)/.test(text))return this.say(help)
    const explicit=/^\/astra( |$)/.test(text)
    const prompt=text.replace(/^\/(3d|astra)\s*/,"").trim()
    const s=norm(prompt)
    if(!prompt||/^(merhaba|selam|hey|yardim|tesekkurler|tamam)[!. ]*$/.test(s))return this.say(help)
    if(astraEnabled(this.env)&&!/^\/3d /.test(text)){
      const edit=prior?.type==="astra"&&/^(simdi|biraz|daha|ayni|kamera|gece olsun|gunduz olsun|duzelt|degistir|ekle|cikar|devam|onceki|bunu|buna|sonuna|basina)/.test(s)
      const brief=edit?prior.brief+"\n"+prompt:prompt
      const duration=s.match(/(\d+)\s*(?:saniye|sn\b|s\b)/)
      const seconds=duration?Number(duration[1]):edit?prior.seconds:15
      if(seconds<2||seconds>20)return this.say("3B süre 2–20 saniye olmalı.")
      if(brief.length>2300)return this.say("Taslak çok uzun. /sifirla ile baştan başla.")
      return this.preview({type:"astra",seconds,brief})
    }
    if(explicit)return this.say("Astra kapalı. /kafe ile ücretsiz örneği dene.")
    if(/^(kafe|cafe)$/.test(s)||(/\b(kafe|cafe)/.test(s)&&/cay/.test(s)&&/sarisin/.test(s)&&/esmer/.test(s)&&/(uc|3)\s*kisi/.test(s)&&/(alti|6)\s*kisi/.test(s)))
      return this.preview({type:"cafe",seconds:15})
    if(/^(kopek|kelebek|(\d+\s*(sn|saniye)\s+)?(\d+\s+)?domino)$/.test(s)){
      try{return this.preview(local(text))}catch{return this.say("Örnek /klasik 4 sn 12 domino")}
    }
    let built
    try{built=parse(prompt,prev)}catch{return this.say("3B süre 2–20 saniye olmalı.")}
    if(built)return this.preview(built,null,"Yerleşik Three.js")
    await this.db.delete("draft")
    return this.say("Bu isteği hazır sahneler karşılamıyor. Film başlatmadım. "+(astraEnabled(this.env)?"Serbest metin için /3d olmadan yaz.":"Serbest üretim için Astra kapalı.")+" /kafe veya /test ile örnek deneyebilirsin.")
  }
  async planAI(kind,input){
    {
      if(!this.env.AI || this.env.WORKERS_AI_OFF==="yes")return this.say("Yapay zekâ planlaması kapalı. Balon, vapur, tramvay, araba veya roket yaz.")
      const day=Math.floor(Date.now()/86400000),budget=await this.db.get("budget")
      const count=budget?.day===day?budget.count:0
      if(count>=12)return this.say("Bugünkü 12 yapay zekâ taslağı kullanıldı. Hazır sahneler için /yardim yaz.")
      await this.db.put("budget",{day,count:count+1})
    }
    return this.queue(kind,input)
  }
  async queue(kind,input){
    if(kind!=="ai")await this.db.delete("draft")
    await this.db.put({task:{kind,input},busy:{until:Date.now()+900000,status:"İşleniyor…"}})
    await this.db.setAlarm(Date.now()+100)
    await this.say(kind==="ai"?"Çizim planı hazırlanıyor…":kind==="photo"?"Video isteği başlatılıyor…":"GitHub’a aktarılıyor…")
  }
  async alarm(){
    const task=await this.db.get("task")
    if(!task){
      const draft=await this.db.get("draft")
      if(draft && draft.until<=Date.now())await this.db.delete("draft")
      const busy=await this.db.get("busy")
      if(busy && busy.until<=Date.now())await this.finish("İş zaman aşımına uğradı. /tekrar ile son taslağı açabilirsin.")
      else if(busy?.sha){
        await this.db.setAlarm(busy.until)
        if(!busy.sending && !busy.warned){
          const status=busy.status+"\nHenüz video ulaşmadı. İş başarısızsa /serbest ile beklemeyi kaldırabilirsin."
          await this.db.put("busy",{...busy,warned:true,status})
          await this.say(status).catch(()=>{})
        }
      }
      return
    }
    await this.db.delete("task")
    await this.db.setAlarm(Date.now()+901000)
    const {kind,input}=task
    try {
      if(kind==="ai"){
        const plan=await design(this.env.AI,input)
        await this.db.delete("busy")
        return await this.preview(plan)
      }
      if(kind==="photo")return await this.animate(input)
      if(kind!=="commit")return await this.finish("Eski taslak iptal edildi. Konuyu tekrar yaz.")
      const {id,origin}=input
      const custom=input.plan.type==="astra"
      const plan=custom?{type:"astra",seconds:input.plan.seconds}:input.plan
      const bytes=new TextEncoder().encode(JSON.stringify({origin,plan},null,2)+"\n")
      const response=await this.github("/contents/sahneler/telegram/"+id+".json",{method:"PUT",
        body:JSON.stringify({branch,message:"Kare film "+id,content:btoa(String.fromCharCode(...bytes))})})
      if(!response.ok)throw new Error("GitHub")
      const sha=(await response.json()).commit.sha
      const status="GitHub Actions’a gönderildi.\nhttps://github.com/"+repo+"/commit/"+sha+"/checks"
      const until=Date.now()+45*60000
      await this.db.put("busy",{sha,status,until,...(custom?{brief:input.plan.brief,seconds:plan.seconds,stage:"write"}:{})})
      await this.db.setAlarm(Date.now()+180000)
      await this.say(status).catch(()=>{})
    }catch{
      const msg={ai:"Çizim planı oluşturulamadı. Daha kısa bir fikir dene veya /arsiv yaz.",
        photo:"Video alınamadı. Yeniden denemeden önce Cloudflare kullanımını kontrol et. Otomatik tekrar yapılmadı.",
        commit:"GitHub’a aktarım doğrulanamadı. Dalı, son commit’i ve Contents yazma iznini kontrol et."}
      await this.finish(msg[kind])
    }
  }
  async finish(status,notify=true){
    await this.db.put("status",status)
    await this.db.delete(["busy","image"])
    if(notify)await this.say(status).catch(()=>{})
  }
  async delivery(req,origin,path){
    // Diagnostics exercise the same signature and file checks, never send a message.
    const probe=path==="/probe"
    const job=await this.db.get("busy")
    const sha=probe?req.headers.get("X-Kare-Commit"):job?.sha
    if(!sha || !/^[a-f0-9]{40}$/.test(sha))return reply("NO_JOB",403)
    if(!probe && (job.until<=Date.now() || job.sending))return reply("EXPIRED",409)
    const code=await diagnose(req.headers.get("Authorization"),origin,sha).catch(()=>"OIDC")
    if(code!=="OK")return reply(code,403)
    if(probe){
      const video=await req.blob()
      if(video.size<64 || video.size>48000000 || await video.slice(4,8).text()!=="ftyp")return reply("FILE",400)
      const owner=await this.db.get("owner")
      if(!owner)return reply("PAIR",409)
      try{
        const me=await this.telegram("getMe")
        const hook=await this.telegram("getWebhookInfo")
        if(me.id!==await this.db.get("bot") || hook.url!==origin+"/hook")return reply("WEBHOOK",409)
        const chat=await this.telegram("getChat",{chat_id:owner})
        if(chat.id!==owner || chat.type!=="private")return reply("CHAT",409)
        return new Response("ok",{headers:{"Cache-Control":"no-store","X-Kare-Version":"3d-v3.1"}})
      }catch(err){return reply("TELEGRAM_"+(err.code||"NETWORK"),502)}
    }
    const current=await this.db.get("busy")
    if(current?.sha!==job.sha || current.sending)return no()
    if(path==="/direction")return this.direction(req,current)
    if(path==="/video"&&current.brief&&current.stage!=="accepted")return no()
    await this.db.put("busy",{...current,sending:true})
    if(path==="/error"){await this.finish((current.brief?"Astra üretimi veya görsel kontrol tamamlanamadı. Otomatik yeniden deneme yok.":"Video kontrolü geçemedi.")+"\n"+current.status);return reply()}
    try{
      const film=await req.blob()
      if(film.size<64 || film.size>48000000 || await film.slice(4,8).text()!=="ftyp")throw new Error("mp4")
      const form=new FormData()
      form.append("chat_id",String(await this.db.get("owner")))
      form.append("video",film,"kare.mp4")
      form.append("supports_streaming","true")
      form.append("caption","Kare Atölyesi • "+job.sha.slice(0,7))
      await this.telegram("sendVideo",form)
      await this.finish("Film teslim edildi • "+job.sha.slice(0,7),false)
      return reply()
    }catch(err){
      await this.finish("Video Telegram’a teslim edilemedi. /tekrar ile son planı yeniden açabilirsin.")
      return reply("TELEGRAM_"+(err.code||"NETWORK"),502)
    }
  }
  async direction(req,job){
    if(!job?.brief||!astraEnabled(this.env)||!req.body)return no()
    // Proxies can omit Content-Length. Bound the actual stream, even on chunked requests.
    const limit=1200000
    if(Number(req.headers.get("Content-Length"))>=limit)return no()
    const bytes=new Uint8Array(limit)
    let used=0,data
    for await(const chunk of req.body){
      if(used+chunk.byteLength>=limit)return no()
      bytes.set(chunk,used)
      used+=chunk.byteLength
    }
    try{data=JSON.parse(new TextDecoder().decode(bytes.subarray(0,used)))}catch{return no()}
    const {stage,images=[],failure=""}=data||{}
    if(!["write","review","verify"].includes(stage)||!Array.isArray(images)||!["","compile","empty"].includes(failure))return no()
    if(stage==="write"?(images.length||failure):(failure?images.length||stage==="verify":images.length!==6))return no()
    if(images.some(v=>typeof v!=="string"||v.length>190000||!v.startsWith("/9j/")||!/^[A-Za-z0-9+/=]+$/.test(v)))return no()
    const current=await this.db.get("busy")
    if(current?.sha!==job.sha||current.stage!==stage||current.sending||current.until<=Date.now())return no()
    const status={write:"Astra sahneyi yazıyor.",review:"Astra önizlemeleri inceliyor.",verify:"Astra düzeltmeyi kontrol ediyor."}[stage]
    await this.db.put("busy",{...current,stage:"pending",status})
    try{
      const result=await direct(this.env,current,{stage,images,failure})
      const active=await this.db.get("busy")
      if(active?.sha!==job.sha||active.sending||active.stage!=="pending")return no()
      const next=result.decision==="accept"?"accepted":result.decision==="decline"?"declined":stage==="write"?"review":"verify"
      await this.db.put("busy",{...active,stage:next,source:result.code||"",status:next==="accepted"?"Görsel kontrol geçti. Film hazırlanıyor.":next==="declined"?"Sahne onaylanmadı.":"Önizleme hazırlanıyor."})
      return Response.json(result,{headers:{"Cache-Control":"no-store"}})
    }catch(err){
      const tag=err?.name==="TypeError"?"ASTRA_NETWORK":err?.name==="SyntaxError"?"ASTRA_JSON":err?.name==="TimeoutError"?"ASTRA_TIMEOUT":"ASTRA_RESPONSE"
      return reply(tag,502)
    }
  }
  async image(req){
    const d=await this.db.get("image")
    if(!d || d.until<Date.now() || !same(new URL(req.url).searchParams.get("key"),d.key))return no()
    const r=await fetch("https://api.telegram.org/file/bot"+botToken(this.env)+"/"+d.path,{redirect:"manual"})
    if(!r.ok)return no()
    return new Response(r.body,{headers:{"Content-Type":"image/jpeg","Cache-Control":"private, no-store","X-Robots-Tag":"noindex"}})
  }
  async animate({file,prompt}){
    if(this.env.WAN_ENABLED!=="yes")throw new Error("disabled")
    const data=await this.telegram("getFile",{file_id:file})
    if(!/^photos\/[a-zA-Z0-9_-]+\.jpg$/.test(data.file_path)||data.file_size>8000000)throw new Error("photo")
    const key=random()+random()
    await this.db.put("image",{key,path:data.file_path,until:Date.now()+600000})
    const image=await this.db.get("origin")+"/image.jpg?key="+key
    const r=await this.env.AI.run("alibaba/wan-2.7-i2v",{image,prompt,duration:5,resolution:"720P"})
    const video=r.result?.video||r.video
    if(typeof video!=="string" || !video.startsWith("https://"))throw new Error("video")
    await this.telegram("sendVideo",{chat_id:await this.db.get("owner"),video,caption:"Kare Atölyesi • Wan • 5 sn"})
    await this.finish("Video teslim edildi.",false)
  }
}
