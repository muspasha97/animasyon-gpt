// Only signed pushes by this repository's Telegram workflow may deliver a film.
const issuer="https://token.actions.githubusercontent.com"
const repo="muspasha97/animasyon-gpt"
const ref="refs/heads/telegram-hibrit"
function bytes(s){
  return Uint8Array.from(atob(s.replaceAll("-","+").replaceAll("_","/")),c=>c.charCodeAt(0))
}
function decode(s){return JSON.parse(new TextDecoder().decode(bytes(s)))}
export async function diagnose(auth,origin,sha,load=fetch){
  if(!sha || !auth?.startsWith("Bearer ") || auth.length>14000)return "AUTH"
  const parts=auth.slice(7).split(".")
  if(parts.length!==3)return "JWT"
  const [h,p,s]=parts
  const header=decode(h),claims=decode(p),now=Date.now()/1000
  if(header.alg!=="RS256" || !header.kid || claims.iss!==issuer)return "ISSUER"
  if(claims.aud!==origin)return "AUDIENCE"
  if(!(claims.exp>now && claims.nbf<=now+30))return "TIME"
  if(claims.repository!==repo || String(claims.repository_id)!=="1500045767")return "REPO"
  if(claims.ref!==ref || claims.sha!==sha || claims.event_name!=="push")return "REF"
  if(claims.workflow_ref!==repo+"/.github/workflows/kare-bot.yml@"+ref)return "WORKFLOW"
  const response=await load(issuer+"/.well-known/jwks",{redirect:"manual"})
  if(!response.ok)return "KEYS"
  const key=(await response.json()).keys.find(k=>k.kid===header.kid && k.kty==="RSA")
  if(!key)return "KID"
  const pub=await crypto.subtle.importKey("jwk",key,{name:"RSASSA-PKCS1-v1_5",hash:"SHA-256"},false,["verify"])
  return await crypto.subtle.verify("RSASSA-PKCS1-v1_5",pub,bytes(s),new TextEncoder().encode(h+"."+p))?"OK":"SIGNATURE"
}
export async function verify(...args){return (await diagnose(...args))==="OK"}
