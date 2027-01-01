import React from 'react';
import imageVariants from './image-variants.json';
import logos from './logos.json';

const A=import.meta.env.BASE_URL+'assets/';
// Keep original artwork intact; only the source canvas margins are compensated.
export function logoStyle(id){const logo=logos[id];return {'--logo-mono':logo.filter,'--logo-color-bg':logo.background};}
export function LogoArt({id,lazy=false}){
 const {file,width,height,crop:[x,y,w,h]}=logos[id];
 return <span className="brand-art" aria-hidden="true"><span className="brand-crop" style={{'--logo-ratio':w/h}}><img src={A+imageVariants.logos[file]} alt="" loading={lazy?'lazy':'eager'} draggable="false" style={{width:`${width/w*100}%`,height:`${height/h*100}%`,left:`${-x/w*100}%`,top:`${-y/h*100}%`}}/></span></span>;
}
