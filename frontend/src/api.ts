export const API='/api/v1';
export async function request(path:string,init:RequestInit={}){
  const res=await fetch(`${API}${path}`,{...init,headers:{'Content-Type':'application/json',...(init.headers||{})}})
  if(!res.ok){let detail=`HTTP ${res.status}`;try{const body=await res.json();detail=typeof body.detail==='string'?body.detail:JSON.stringify(body.detail||body)}catch{};throw new Error(detail)}
  return res.json()
}
export async function post(path:string,payload:any){return request(path,{method:'POST',body:JSON.stringify(payload)})}
export async function put(path:string,payload:any){return request(path,{method:'PUT',body:JSON.stringify(payload)})}
export const money=(n:any)=>n==null?'—':`₹${Number(n).toLocaleString('en-IN',{maximumFractionDigits:0})}`;
export const num=(n:any)=>n==null?'—':Number(n).toLocaleString('en-IN',{maximumFractionDigits:1});
export const pct=(n:any)=>n==null?'—':`${Number(n).toFixed(1)}%`;
