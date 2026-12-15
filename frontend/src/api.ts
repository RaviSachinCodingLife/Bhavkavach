import {useEffect,useState} from "react";
export interface Series{dates:string[];price:number[];anomaly:number[];latest:{price:number;forecast:number;risk:number}}
export interface Alert{crop:string;market:string;price:number;forecast:number;risk:number}
export interface Compare{market:string;price:number;risk:number}
export interface Model{metrics:Record<string,number>;importance:Record<string,number>}
export const BASE = (import.meta.env.VITE_API_URL ?? "").replace(/\/$/, "");
export interface Options{crops:string[];markets:string[]}
async function get<T>(path:string):Promise<T>{const r=await fetch(BASE+"/api"+path);if(!r.ok)throw new Error("Server replied "+r.status);return r.json() as Promise<T>}
export function useApi<T>(path:string|null,tick:number){
  const [s,set]=useState<{key:string;data?:T;error?:string}>({key:""});
  const key=path===null?"":path+"#"+tick;
  useEffect(()=>{if(path===null)return;let live=true;get<T>(path).then(d=>{if(live)set({key,data:d})},()=>{if(live)set({key,error:"Cannot reach the BhavKavach server. Is python run.py running?"})});return()=>{live=false}},[key]);
  return s.key===key?s:{key}}

