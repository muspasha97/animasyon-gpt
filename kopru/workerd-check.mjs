// Run the deployed modules in workerd with isolated storage and simulated external APIs.
import { createRequire } from "node:module"
import assert from "node:assert/strict"
import { readFileSync } from "node:fs"
const require=createRequire(import.meta.url)
const {Miniflare,Response}=createRequire(require.resolve("wrangler/package.json"))("miniflare")
const config=JSON.parse(readFileSync("wrangler.jsonc","utf8"))
const compatibilityDate=config.compatibility_date
const origin="https://kare-telegram-hibrit.demo.workers.dev"
const code="setup-test-only".repeat(2)
const calls=[]
let hook
const mf=new Miniflare({workers:[{
  compatibilityDate,
  modules:true,
  scriptPath:config.main,
  bindings:{TELEGRAM_BOT_TOKEN:"1:"+"x".repeat(35),KARE_GITHUB_TOKEN:"example",KURULUM_KODU:code},
  durableObjects:{STUDIO:{className:"Studio",useSQLite:true}},
  outboundService:async req=>{
    const url=new URL(req.url)
    if(url.hostname==="api.github.com"){
      calls.push("GitHub")
      return Response.json({name:"kare-bot.yml"})
    }
    assert.equal(url.hostname,"api.telegram.org")
    const method=url.pathname.split("/").at(-1)
    calls.push(method)
    if(method==="setWebhook")hook=await req.json()
    const result={getMe:{username:"Example_test_bot",id:1},getWebhookInfo:{url:""},setWebhook:true,sendMessage:{message_id:7}}[method]
    return Response.json({ok:true,result})
  }
}]})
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
}finally{await mf.dispose()}
