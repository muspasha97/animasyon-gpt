// Accept only this repository's publication workflow and the approved commit.
const issuer="https://token.actions.githubusercontent.com"
const repo="muspasha97/animasyon-gpt"
const ref="refs/heads/telegram-hibrit"
function bytes(s) {
  return Uint8Array.from(atob(s.replaceAll("-","+").replaceAll("_","/")),c=>c.charCodeAt(0))
}
function decode(s){return JSON.parse(new TextDecoder().decode(bytes(s)))}
export async function verify(auth,origin,sha,load=fetch) {
  if(!sha || !auth?.startsWith("Bearer ") || auth.length>14000) return false
  const parts=auth.slice(7).split(".")
  if(parts.length!==3)return false
  const [h,p,s]=parts
  const header=decode(h),claims=decode(p),now=Date.now()/1000
  if(header.alg!=="RS256" || !header.kid || claims.iss!==issuer || claims.aud!==origin ||
     !(claims.exp>now && claims.nbf<=now+30) || claims.repository!==repo || claims.repository_id!=="1500045767" ||
     claims.ref!==ref || claims.sha!==sha || claims.event_name!=="push" ||
     claims.workflow_ref!==repo+"/.github/workflows/kare-bot.yml@"+ref) return false
  const response=await load(issuer+"/.well-known/jwks",{redirect:"manual"})
  if(!response.ok)throw new Error("jwks")
  const key=(await response.json()).keys.find(k=>k.kid===header.kid && k.kty==="RSA")
  if(!key)return false
  const pub=await crypto.subtle.importKey("jwk",key,{name:"RSASSA-PKCS1-v1_5",hash:"SHA-256"},false,["verify"])
  return crypto.subtle.verify("RSASSA-PKCS1-v1_5",pub,bytes(s),new TextEncoder().encode(h+"."+p))
}
