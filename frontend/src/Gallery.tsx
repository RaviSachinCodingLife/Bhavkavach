import {Box,Typography} from "@mui/material";
import Tilt from "./Tilt";
const ITEMS:[string,string,string][]=[["Onion","#c084fc","Lasalgaon, Nashik"],["Tomato","#ef4444","Pimpalgaon"],["Potato","#d6a35c","Pune APMC"],["Cabbage","#86efac","Solapur"],["Green chilli","#15803d","Nagpur"],["Carrot","#fb923c","Nashik"]];
function Crate({color}:{color:string}){return <svg viewBox="0 0 200 120" style={{width:"100%",display:"block"}} aria-hidden>
  <defs><linearGradient id={"g"+color.slice(1)} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={color}/><stop offset="1" stopColor="#052e1f" stopOpacity=".55"/></linearGradient></defs>
  <rect width="200" height="120" fill="#ecfdf5"/>{Array.from({length:21},(_,i)=><circle key={i} cx={22+(i%7)*26+(i>6?13:0)} cy={44-Math.floor(i/7)*4+Math.floor(i/7)*0} r="14" fill={"url(#g"+color.slice(1)+")"}/>)}
  <rect x="8" y="58" width="184" height="52" rx="6" fill="#b45309"/>{[68,84,100].map(y=><rect key={y} x="8" y={y} width="184" height="5" fill="#78350f" opacity=".5"/>)}</svg>}
export default function Gallery({photos}:{photos:string[]}){
  return <><Typography color="text.secondary" sx={{mb:2}}>Illustrated mandi crates. Drop your own photos into the <b>gallery</b> folder and they appear here.</Typography>
  <Box sx={{display:"grid",gap:2,gridTemplateColumns:"repeat(auto-fit,minmax(min(260px,100%),1fr))"}}>
   {photos.map((p,i)=><Tilt key={p} delay={i*.05}><Box component="img" src={p} alt="Mandi" loading="lazy" sx={{width:"100%",height:200,objectFit:"cover",borderRadius:2}}/></Tilt>)}
   {ITEMS.map(([n,c,w],i)=><Tilt key={n} delay={(photos.length+i)*.05}><Crate color={c}/><Typography fontWeight={800} sx={{mt:1}}>{n}</Typography><Typography variant="body2" color="text.secondary">{w}</Typography></Tilt>)}</Box></>}
