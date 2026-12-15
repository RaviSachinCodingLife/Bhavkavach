import {ReactNode,MouseEvent} from "react";
import {motion,useMotionValue,useSpring,useMotionTemplate} from "framer-motion";
import {Card} from "@mui/material";
/** 3D tilt card with a spotlight that follows the mouse (Aceternity-style effect). */
export default function Tilt({children,depth=14,delay=0}:{children:ReactNode;depth?:number;delay?:number}){
  const rx=useSpring(useMotionValue(0),{stiffness:160,damping:16}),ry=useSpring(useMotionValue(0),{stiffness:160,damping:16});
  const x=useMotionValue(-999),y=useMotionValue(-999),glow=useMotionTemplate`radial-gradient(240px circle at ${x}px ${y}px,#10b98133,transparent 75%)`;
  const move=(e:MouseEvent<HTMLDivElement>)=>{const r=e.currentTarget.getBoundingClientRect(),px=(e.clientX-r.left)/r.width,py=(e.clientY-r.top)/r.height;ry.set((px-.5)*depth);rx.set(-(py-.5)*depth);x.set(e.clientX-r.left);y.set(e.clientY-r.top)};
  const leave=()=>{rx.set(0);ry.set(0);x.set(-999);y.set(-999)};
  return <div style={{perspective:900,minWidth:0}}><motion.div initial={{opacity:0,y:24}} animate={{opacity:1,y:0}} transition={{delay}} onMouseMove={move} onMouseLeave={leave} style={{rotateX:rx,rotateY:ry,transformStyle:"preserve-3d",height:"100%"}}>
    <Card variant="outlined" sx={{height:"100%",p:2.5,position:"relative",overflow:"hidden",borderColor:"#d1fae5",boxShadow:"0 12px 32px #05966914"}}><motion.div style={{position:"absolute",inset:0,background:glow,pointerEvents:"none"}}/><div style={{transform:"translateZ(30px)"}}>{children}</div></Card></motion.div></div>}
