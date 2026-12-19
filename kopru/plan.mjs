export const films = ["Kızıl Yol","Gölün Sabahı","Ormanın Kalbindeki Sandık","Dolmabahçe’de Kupa Gecesi","Fener","Son Pencere","Işığa Doğru","İyi Uykular","Karlı Dağlar","Manzara Penceresi","Sonbahar Parkı","Sabah Seferi"]
const shapes = "circle box mountain water boat bird pine cloud star rocket moon heart diamond".split(" ")
const effects = ["none","rain","snow","stars"]
const motions = ["linear","ease","arc","float","spin"]
const limits = {x:[-960,1920],y:[-540,1080],w:[1,1920],h:[1,1080],dx:[-1920,1920],dy:[-1080,1080],angle:[-360,360]}
const color = {type:"string",pattern:"^#[0-9a-fA-F]{6}$"}
const choice = list => ({type:"string",enum:list})
const object = properties => ({type:"object",properties,required:Object.keys(properties),additionalProperties:false})
const layer = object({shape:choice(shapes),color,motion:choice(motions),
  ...Object.fromEntries(Object.entries(limits).map(([key,[minimum,maximum]])=>[key,{type:"integer",minimum,maximum}]))})
const schema = object({sky:color,horizon:color,effect:choice(effects),seconds:{type:"integer",minimum:2,maximum:12},
  layers:{type:"array",minItems:1,maxItems:24,items:layer}})
function check(ok){if(!ok) throw new Error("plan")}
function hex(value){check(typeof value==="string" && /^#[0-9a-f]{6}$/i.test(value));return value}
export function vector(s) {
  check(Number.isInteger(s?.seconds) && s.seconds>=2 && s.seconds<=12 && effects.includes(s.effect))
  check(Array.isArray(s.layers) && s.layers.length>=1 && s.layers.length<=24)
  const layers=s.layers.map(l=>{
    check(shapes.includes(l.shape) && motions.includes(l.motion))
    const item={shape:l.shape,color:hex(l.color),motion:l.motion}
    for(const [key,[min,max]] of Object.entries(limits)) {
      check(Number.isInteger(l[key]) && l[key]>=min && l[key]<=max)
      item[key]=l[key]
    }
    return item
  })
  check(layers.some(l=>l.dx || l.dy || l.motion!=="linear" && l.motion!=="ease" || l.shape==="water" || l.shape==="bird"))
  return {type:"vector",seconds:s.seconds,sky:hex(s.sky),horizon:hex(s.horizon),effect:s.effect,layers}
}
export async function design(ai, prompt) {
  const result=await ai.run("@cf/meta/llama-3.3-70b-instruct-fp8-fast",{
    messages:[{role:"system",content:
      "Design an original animated vector illustration from a Turkish idea, in JSON. Only use the schema. No copying protected characters, real people, explicit or harmful content. Never repeat the prompt. Use 6-14 well-composed layers, background to foreground, restrained contrasting colors. Canvas 960x540, origin top left, y down, centered coordinates x,y for each shape. w,h full sizes. dx,dy are total displacements, not destination. angle in degrees clockwise. Sky is a vertical sky-to-horizon gradient. A rocket points up. A boat includes sails, water is a rectangle, birds flap. At least one main subject must move visibly. Combine primitives for custom illustrations. Default 6 seconds. No labels or code."},
      {role:"user",content:prompt}],
    max_tokens:2600,temperature:0.35,response_format:{type:"json_schema",json_schema:schema}})
  return vector(typeof result.response==="string"?JSON.parse(result.response):result.response)
}
const norm = s => s.toLocaleLowerCase("tr-TR").replace(/[çğıöşü]/g,c=>"cgiosu"["çğıöşü".indexOf(c)])
const words = "tramvay vapur gemi tekne araba otomobil balon yelkenli top küre".split(" ")
const palette = "kırmızı turuncu sarı mavi lacivert yeşil mor beyaz pembe siyah altın turkuaz".split(" ")
const dict = [...words,...palette].map(v=>[norm(v),v])
// Emit only vocabulary from the renderer. Never commit user text or identifiers.
export function local(text) {
  const data=norm(text.trim())
  if(["/kopek","kopek","/kelebek"].includes(data))return {type:"puppy"}
  if(/^\/film\s+\d+$/.test(data)) {
    const n=Number(data.split(/\s+/)[1])
    check(n>=1 && n<=films.length)
    return {type:"archive",index:n}
  }
  const rows=data.split(/[\n|]/).filter(x=>x.trim())
  check(rows.length>0 && rows.length<=4)
  let total=0
  const shots=rows.map(r=>{
    const seconds=Number(r.match(/(\d+)\s*(?:sn\b|saniye)/)?.[1]||4)
    total+=seconds
    check(seconds>=2 && seconds<=12 && total<=24)
    if(r.includes("domino")){
      const count=Number(r.match(/(\d+)\s*(?:adet\s*)?domino/)?.[1]||20)
      check(count>=8 && count<=32)
      return seconds+" sn "+count+" domino"+(r.includes("kirmizi")?" kirmizi ve fildisi":"")
    }
    const picked=(r.match(/[a-z]+/g)||[]).map(s=>dict.find(([k])=>
      k==="top"?/^top(u|a|un|lar|lari)?$/.test(s):s.startsWith(k))?.[1]).filter(Boolean)
    const things=picked.filter(v=>words.includes(v))
    check(things.length && picked.length<=16 && (!things.some(x=>["top","küre"].includes(x)) || things.length===1))
    return [seconds,"sn",...picked,/gece|yildiz|ay isigi/.test(r)?"gece":/aksam|gun ?bat|alacakaranlik/.test(r)?"aksam":"",
      r.includes("sola")?"sola":"",r.includes("yagmur")?"yagmur":"",r.includes("yak")?"yakin":"",
      r.includes("hizli")?"hizli":r.includes("yavas")?"yavas":""].filter(Boolean).join(" ")
  })
  return {type:"studio",story:shots.join("\n")}
}
export function describe(plan){
  if(plan.type==="puppy")return "Çiçekçinin Çırağı • 7 sn • Köpek ve kelebek"
  if(plan.type==="archive") return films[plan.index-1]
  if(plan.type==="studio") return plan.story
  return plan.seconds+" sn • Yeni çizim\n"+plan.layers.map(l=>l.shape).join(" · ")
}
