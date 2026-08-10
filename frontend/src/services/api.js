const API_URL=import.meta.env.VITE_API_URL||"http://localhost:8000";
async function request(endpoint,options={}){const r=await fetch(`${API_URL}${endpoint}`,{headers:{"Content-Type":"application/json",...(options.headers||{})},...options});const d=await r.json();if(!r.ok)throw new Error(d.detail||d.error||"Request failed");return d;}
export const formatJson=v=>request("/api/json/format",{method:"POST",body:JSON.stringify({data:v})});
export const minifyJson=v=>request("/api/json/minify",{method:"POST",body:JSON.stringify({data:v})});
export const encodeBase64=v=>request("/api/encoding/base64/encode",{method:"POST",body:JSON.stringify({value:v})});
export const encodeUrl=v=>request("/api/encoding/url/encode",{method:"POST",body:JSON.stringify({value:v})});
export const decodeJwt=v=>request("/api/tokens/jwt/decode",{method:"POST",body:JSON.stringify({token:v})});
export const generateUuid=()=>request("/api/utilities/uuid");
export const getTimestamp=()=>request("/api/utilities/timestamp");
export const generateHash=v=>request("/api/utilities/hash",{method:"POST",body:JSON.stringify({value:v})});
export const testRegex=(pattern,text)=>request("/api/text/regex/test",{method:"POST",body:JSON.stringify({pattern,text})});
export const compareText=(left,right)=>request("/api/text/diff",{method:"POST",body:JSON.stringify({left,right})});
export const csvToJson=v=>request("/api/text/csv/to-json",{method:"POST",body:JSON.stringify({csv_text:v})});
export const formatSql=v=>request("/api/sql/format",{method:"POST",body:JSON.stringify({sql:v})});
export const getStats=()=>request("/api/stats");
