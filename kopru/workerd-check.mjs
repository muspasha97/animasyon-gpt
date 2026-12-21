// Run the deployed modules in workerd with isolated storage and simulated external APIs.
import assert from "node:assert/strict"
import { readFileSync } from "node:fs"
import {Miniflare,Response} from "miniflare"
const config=JSON.parse(readFileSync("wrangler.jsonc","utf8"))
const compatibilityDate=config.compatibility_date
const origin="https://kare-telegram-hibrit.demo.workers.dev"
const code="setup-test-only".repeat(2)
const calls=[]
const movie=process.argv[2]?readFileSync(process.argv[2]):null
const sha="a".repeat(40)
const alg={name:"RSASSA-PKCS1-v1_5",hash:"SHA-256"}
const keys=await crypto.subtle.generateKey({...alg,modulusLength:2048,publicExponent:new Uint8Array([1,0,1])},true,["sign","verify"])
const pub=await crypto.subtle.exportKey("jwk",keys.publicKey)
const messages=[], modelCalls=[]
let hook,committed,delivered=0
const mf=new Miniflare({
  compatibilityDate,
  modules:true,
  scriptPath:config.main,
  bindings:{TELEGRAM_BOT_TOKEN:"1:"+"x".repeat(35),KARE_GITHUB_TOKEN:"example",KURULUM_KODU:code,...(movie?{ASTRA_ENABLED:"yes",OPENAI_API_KEY:"test-only"}:{})},
  durableObjects:{STUDIO:{className:"Studio",useSQLite:true}},
  outboundService:async req=>{
    const url=new URL(req.url)
    if(url.hostname==="token.actions.githubusercontent.com"){
      assert.equal(url.pathname,"/.well-known/jwks")
      return Response.json({keys:[{...pub,kid:"test"}]})
    }
    if(url.hostname==="api.openai.com"){
      const body=await req.json()
      assert.equal(body.model,"gpt-6.3-astra")
      const content=body.input[0].content
      modelCalls.push(content.length-1)
      const decision=modelCalls.length===1?{decision:"replace",code:"module.exports=()=>{}"}:{decision:"accept",code:""}
      return Response.json({status:"completed",output:[{content:[{type:"output_text",text:JSON.stringify(decision)}]}]})
    }
    if(url.hostname==="api.github.com"){
      if(req.method==="PUT"){
        const data=await req.json()
        committed=JSON.parse(Buffer.from(data.content,"base64").toString())
        return Response.json({commit:{sha}})
      }
      calls.push("GitHub")
      return Response.json({name:"kare-bot.yml"})
    }
    assert.equal(url.hostname,"api.telegram.org")
    const method=url.pathname.split("/").at(-1)
    calls.push(method)
    if(method==="setWebhook")hook=await req.json()
    if(method==="sendMessage")messages.push(await req.json())
    if(method==="sendVideo"){
      const data=await req.formData()
      const f=data.get("video")
      assert.equal(data.get("chat_id"),"7")
      assert.equal(f.name,"kare.mp4")
      assert.equal(f.type,"video/mp4")
      assert.equal(data.get("supports_streaming"),"true")
      assert(Buffer.from(await f.arrayBuffer()).equals(movie))
      delivered++
      return Response.json({ok:true,result:{message_id:8}})
    }
    const result={getMe:{username:"Example_test_bot",id:1},getWebhookInfo:{url:""},setWebhook:true,sendMessage:{message_id:7}}[method]
    return Response.json({ok:true,result})
  }
})
try{
  const response=await mf.dispatchFetch(origin+"/kur",{method:"POST",headers:{"Origin":origin,"Content-Type":"application/x-www-form-urlencoded"},
    body:new URLSearchParams({code,name:"https://web.telegram.org/k/#@Example_test_bot"}).toString()})
  const html=await response.text()
  assert.equal(response.status,200,html)
  assert.deepEqual(calls,["getMe","getWebhookInfo","GitHub","setWebhook"])
  assert.equal(hook.url,origin+"/hook")
  const pin=html.match(/example_test_bot\?start=([0-9a-f]{32})/)[1]
  const pair=await mf.dispatchFetch(hook.url,{method:"POST",headers:{"X-Telegram-Bot-Api-Secret-Token":hook.secret_token,"Content-Type":"application/json"},
    body:JSON.stringify({update_id:1,message:{chat:{id:7,type:"private"},from:{id:7},text:"/start "+pin}})})
  assert.equal(pair.status,200)
  assert.equal(calls.at(-1),"sendMessage")
  console.log("workerd pairing OK",compatibilityDate,calls)
  if(movie){
    let update=1
    async function push(text,data){
      const message={chat:{type:"private",id:7},from:{id:7},text}
      const fields=data?{callback_query:{message,from:{id:7},data,id:"demo"}}:{message}
      const r=await mf.dispatchFetch(hook.url,{method:"POST",headers:{"X-Telegram-Bot-Api-Secret-Token":hook.secret_token,"Content-Type":"application/json"},
        body:JSON.stringify({update_id:++update,...fields})})
      assert.equal(r.status,200)
    }
    await push("/3d 2 sn Kapadokya'da balon")
    await push("/3d Mavi olsun daha hızlı gitsin")
    const ok=messages.at(-1).reply_markup.inline_keyboard[0][0].callback_data
    await push("",ok)
    for(let i=0;i<120&&!messages.some(m=>m.text.includes(sha));i++)await new Promise(resolve=>setTimeout(resolve,100))
    assert.deepEqual(committed,{origin,plan:{type:"cinema",world:"valley",paint:"blue",light:"dawn",lens:"film",pace:"fast",seconds:2,objects:[]}})
    const enc=v=>Buffer.from(JSON.stringify(v)).toString("base64url")
    const repository="muspasha97/animasyon-gpt",ref="refs/heads/telegram-hibrit"
    const s=enc({alg:"RS256",kid:"test"})+"."+enc({iss:"https://token.actions.githubusercontent.com",aud:origin,
      repository,ref,sha,event_name:"push",repository_id:"1500045767",nbf:Date.now()/1000-1,exp:Date.now()/1000+200,
      workflow_ref:repository+"/.github/workflows/kare-bot.yml@"+ref})
    const token="Bearer "+s+"."+Buffer.from(await crypto.subtle.sign(alg,keys.privateKey,Buffer.from(s))).toString("base64url")
    const send=()=>mf.dispatchFetch(origin+"/video",{method:"POST",headers:{Authorization:token,"Content-Type":"video/mp4"},body:movie})
    const first=await send()
    assert.equal(first.status,200,await first.text())
    assert.equal((await send()).status,403)
    assert.equal(delivered,1)
    await push("/durum")
    assert.match(messages.at(-1).text,/Film teslim edildi/)
    await push("Kafede gitar çalan iki müzisyen")
    assert.equal(modelCalls.length,0)
    const confirm=messages.at(-1).reply_markup.inline_keyboard[0][0]
    assert.match(confirm.text,/Ücretli/)
    await push("",confirm.callback_data)
    for(let i=0;i<120&&messages.filter(m=>m.text.includes(sha)).length<2;i++)
      await new Promise(resolve=>setTimeout(resolve,100))
    assert.deepEqual(committed,{origin,plan:{type:"astra",seconds:15}})
    const direct=(stage,images=[])=>mf.dispatchFetch(origin+"/direction",{method:"POST",
      headers:{Authorization:token,"Content-Type":"application/json"},body:JSON.stringify({stage,images})})
    assert.equal((await send()).status,403)
    const written=await direct("write")
    assert.equal(written.status,200,await written.text())
    assert.equal((await direct("write")).status,403)
    assert.equal((await direct("review",Array(6).fill("/9j/AA=="))).status,200)
    assert.deepEqual(modelCalls,[0,6])
    assert.equal((await send()).status,200)
    assert.equal(delivered,2)
    console.log("workerd OK • OIDC, Astra mock, protected delivery")
    console.log("workerd OK • draft edit, approval, alarm, commit, verified MP4 multipart, replay blocked")
  }
}finally{await mf.dispose()}
