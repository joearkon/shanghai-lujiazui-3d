import React from 'react'
import {Composition, random, registerRoot, useCurrentFrame} from 'remotion'
import {geoGraticule10, geoOrthographic, geoPath} from 'd3-geo'
import {feature} from 'topojson-client'
import world from 'world-atlas/land-110m.json'

const land = feature(world, world.objects.land)
const grid = geoGraticule10()
const frames = 240
const stars = Array.from({length:195}, (_,i) =>
  <circle key={i} cx={1040*random(i)} cy={336*random(-i)}
    r={.45+random(i+2)} fill="#addef2" opacity={.62*random(i+5)}/>
)

// Draw each half of the orbit on its own side of the globe.
function Orbit({angle,back}){
  const pos=a=>[237*Math.cos(a),62*Math.sin(a)]
  const [x,y]=pos(angle)
  const half=back?-1:1
  return <g transform="rotate(-22)">
    <path d={back?'M-237 0 A237 62 0 0 1 237 0':'M237 0 A237 62 0 0 1 -237 0'}
      stroke="#f6eac5" strokeWidth="1.4" opacity={back ? .31 : .64} fill="none"/>
    {Array.from({length:64},(_,i)=>{
      const a=angle+i*.021
      if(half*Math.sin(a+.0105)<0)return null
      return <path key={i} d={`M${pos(a)} L${pos(a+.021)}`} stroke="#fff1c6"
        strokeLinecap="round" strokeWidth={4.5-i*.047} opacity={1-i/64}/>
    })}
    {(Math.sin(angle)<0)===back && <g transform={`translate(${x} ${y}) rotate(22)`}>
      <circle r="33" fill="url(#glow)"/>
      <path d="M0 -19Q3 -3 16 0Q3 3 0 19Q-3 3 -16 0Q-3 -3 0 -19" fill="#ffd070"/>
      <circle r="3.4" fill="#fffae4"/>
    </g>}
  </g>
}

function Globe(){
  const t=useCurrentFrame()/frames
  const project=geoOrthographic().scale(134).translate([0,0])
    .rotate([-120+360*t,-17, -10]).precision(.23)
  const path=geoPath(project).digits(2)
  const angle=.13-4*Math.PI*t
  return <svg width="1040" height="336" style={{background:'#07162c'}}>
    <defs>
      <radialGradient id="sea" cx=".28" cy=".27" r=".78">
        <stop stopColor="#246c87"/><stop offset="1" stopColor="#102747"/>
      </radialGradient>
      <linearGradient id="land" x1="-92" x2="86" y1="-101" y2="101" gradientUnits="userSpaceOnUse">
        <stop stopColor="#a0f9d9"/><stop offset=".53" stopColor="#4ab8bf"/><stop offset="1" stopColor="#416aaa"/>
      </linearGradient>
      <radialGradient id="rim">
        <stop offset=".9" stopColor="#80f4f1" stopOpacity="0"/>
        <stop offset="1" stopColor="#85edf8" stopOpacity=".54"/>
      </radialGradient>
      <radialGradient id="halo">
        <stop offset=".68" stopColor="#348ed1" stopOpacity=".26"/>
        <stop offset="1" stopColor="#348ed1" stopOpacity="0"/>
      </radialGradient>
      <radialGradient id="glow">
        <stop stopColor="#ffb95e" stopOpacity=".6"/><stop offset="1" stopColor="#ffb95e" stopOpacity="0"/>
      </radialGradient>
    </defs>
    {stars}
    <g transform="translate(748 168)">
      <circle r="190" fill="url(#halo)"/>
      <Orbit angle={angle} back/>
      <circle r="134" fill="url(#sea)"/>
      <path d={path(land)} fill="url(#land)" stroke="#87d4da" strokeWidth=".42"/>
      <path d={path(grid)} stroke="#c3ecec" strokeOpacity=".16" strokeWidth=".8" fill="none"/>
      <circle r="134" stroke="#bafcff" fill="url(#rim)"/>
      <Orbit angle={angle} back={false}/>
    </g>
    <text x="276" y="172" textAnchor="middle" fontSize="83" fontFamily="SimSun, Noto Serif CJK SC, serif" fontWeight="bold" letterSpacing="10" fill="#fff5dc">漫游计划</text>
    <path d="M97 225h52m244 0h52" stroke="#d6b679" strokeWidth="1.5"/>
    <text x="274" y="232" textAnchor="middle" fontSize="20" fontFamily="Arial" letterSpacing="5" fontWeight="bold" fill="#9ce5ea">WANDER PLAN</text>
  </svg>
}

registerRoot(()=> <Composition id="Globe" component={Globe} width={1040} height={336} durationInFrames={frames} fps={20}/>)
