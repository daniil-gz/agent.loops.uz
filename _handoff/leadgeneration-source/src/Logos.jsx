import React from 'react';
import imageVariants from './image-variants.json';
import logos from './logos.json';

const A=import.meta.env.BASE_URL+'assets/';
// Keep original artwork intact; only the source canvas margins are compensated.
export function logoStyle(id){const logo=logos[id];return {'--logo-mono':logo.filter,'--logo-color-bg':logo.background};}
// Two stacked layers (mono over the frame with multiply, colour without blending): states only cross-fade opacity.
// compact: use logos.json "compact" crop (emblem only) in small square frames.
export function LogoArt({id,lazy=false,compact=false}){
 const {file,width,height,crop,compact:small}=logos[id];
 const [x,y,w,h]=(compact&&small)||crop;
 const img={width:`${width/w*100}%`,height:`${height/h*100}%`,left:`${-x/w*100}%`,top:`${-y/h*100}%`};
 return <span className="brand-art" aria-hidden="true">{['mono','color'].map(layer=><span className={`brand-crop brand-crop--${layer}`} style={{'--logo-ratio':w/h}} key={layer}><img src={A+imageVariants.logos[file]} alt="" loading={lazy?'lazy':'eager'} draggable="false" style={img}/></span>)}</span>;
}
