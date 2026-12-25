/**
 * Standalone SVG, no helper or dependencies. Analytic demonstration, no measurements.
 * A one-second chirp, a sliding Hann window and one slice of the same transform.
 * Usage: node chirp.mjs OUT
 */
import {mkdir,writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import assert from 'node:assert/strict';
const [out]=process.argv.slice(2);
if(!out)throw Error('Supply an output directory');
const tau=2*Math.PI;
const x=t=>Math.sin(tau*(6*t+12*t*t)); // instantaneous frequency 6 + 24t Hz
const window=(t,c)=>Math.abs(t-c)<=.125 ? .5+.5*Math.cos(4*tau*(t-c)) : 0;
const samples=Array.from({length:257},(_,n)=>[n/256,x(n/256)]);
function amplitude(center,hz) {
  let a=0,b=0;
  for(const [t,value] of samples){
    const weighted=value*window(t,center);
    a+=weighted*Math.cos(tau*hz*t);
    b-=weighted*Math.sin(tau*hz*t);
  }
  return Math.hypot(a,b);
}
// Zero outside [0,1]. Sample the same spectrum on both plots.
const frames=Array.from({length:81},(_,i)=>Array.from({length:81},(_,j)=>amplitude(i/80,j/2)));
const peak=Math.max(...frames.flat());
const db=a=>Math.max(-36,20*Math.log10(a/peak));
const slice=frames[40].map(db);
const maximum=Math.max(...slice), peakHz=slice.indexOf(maximum)/2;
assert.equal(peakHz,18);
const ramp=['#24223F','#303966','#295886','#22798D','#249B91','#59BB8E','#9BD683','#DBEB8A','#FFF4AD'];
const ink='#1B2535',muted='#445468',accent='#B53A28';
const fmt=n=>Number(n.toFixed(3));
const point=([x,y])=>fmt(x)+' '+fmt(y);
const markup=[];
const push=s=>markup.push(s);
function line(id,from,to,color=ink,width=1.4,extra=''){
  push(`<path id="${id}" d="M${point(from)}L${point(to)}" stroke="${color}" stroke-width="${width}" ${extra}/>`);
}
function text(id,s,x,y,anchor='middle',size=17.5,fill=ink,bold=false){
  push(`<text id="${id}" x="${fmt(x)}" y="${fmt(y)}" font-size="${size}" fill="${fill}" text-anchor="${anchor}"${bold?' font-weight="bold"':''}>${s}</text>`);
}
function heading(id,s,y){
  text('panel-'+id,id,6,y,'start',21.3,ink,true);
  text('heading-'+id,s,48,y,'start',18.5,ink,true);
}
function plot(id,points,color,width){
  push(`<path id="${id}" d="M${points.map(point).join('L')}" fill="none" stroke="${color}" stroke-linejoin="round" stroke-width="${width}"/>`);
}
const X=t=>88+486*t;
const Y=(v,top,bottom,lo,hi)=>bottom-(bottom-top)*(v-lo)/(hi-lo);
const freqY=hz=>Y(hz,266,509,0,40);
const levelY=d=>Y(d,638,790,-36,2);
function axes(id,start,end,values,map){
  line(id+'-y',[88,start],[88,end]);
  for(const [index,v] of values.entries()){
    const y=map(v);
    line(`${id}-yt${index}`,[82,y],[88,y]);
    text(`${id}-yv${index}`,String(v).replace('-','−'),74,y+6,'end');
  }
}
function horizontal(id,y,values,denom,title){
  line(id+'-axis',[88,y],[574,y]);
  for(const [i,v] of values.entries()){
    const cx=X(v/denom);
    line(`${id}-xt${i}`,[cx,y],[cx,y+6]);
    text(`${id}-xv${i}`,String(v),cx,y+26);
  }
  text(id+'-unit',title,331,y+51);
}
function vertical(id,s,cy){
  push(`<g transform="rotate(-90 24 ${cy})">`);
  text(id,s,24,cy+6);
  push('</g>');
}
push(`<svg xmlns="http://www.w3.org/2000/svg" width="89mm" height="113.37mm" viewBox="0 0 672 856" font-family="Arial, sans-serif">
<title>Local spectrum of a linear chirp</title>
<desc>Analytic signal, 6 to 30 Hz over one second. Each spectrum uses a 250 ms Hann window with zero extension. Decibels are relative to the largest sampled magnitude. The central slice peaks at 18 Hz.</desc>
<defs><linearGradient id="levels" x1="0" y1="1" x2="0" y2="0">${ramp.map((color,i)=>`<stop offset="${i/8}" stop-color="${color}"/>`).join('')}</linearGradient></defs>`);

push('<g id="signal">');
heading('a','Linear chirp',26);
text('window-label','250 ms Hann window',X(.5),60,'middle',17.5,accent);
const ts=Array.from({length:1025},(_,i)=>i/1024);
const upper=ts.filter(t=>window(t,.5)>0).map(t=>[X(t),135-49*window(t,.5)]);
const lower=upper.map(([u,v])=>[u,270-v]).reverse();
push(`<path id="window" d="M${upper.concat(lower).map(point).join('L')}Z" fill="#FADBCB"/>`);
line('signal-zero',[88,135],[574,135],'#9EAAB4',1);
plot('input',ts.map(t=>[X(t),135-49*x(t)]),muted,1.4);
plot('weighted',ts.filter(t=>t>=.375&&t<=.625).map(t=>[X(t),135-49*x(t)*window(t,.5)]),accent,2.7);
axes('signal',80,190,[-1,0,1],v=>135-v*49);
vertical('amplitude','Amplitude',135);
push('</g>');
push('<g id="spectrogram">');
heading('b','Time–frequency magnitude',236);
push('<g id="samples" shape-rendering="crispEdges">');
// Batch cells with the same tone into editable, named compound paths within each time bin.
for(const [i,frame] of frames.entries()){
  const byColor=new Map();
  for(const [j,a] of frame.entries()){
    const value=(db(a)+36)/36*8;
    const lo=Math.min(7,Math.floor(value)), mix=value-lo;
    const rgb=ramp.slice(lo,lo+2).map(c=>c.slice(1).match(/../g).map(h=>parseInt(h,16)));
    const color='#'+rgb[0].map((v,k)=>Math.round(v+(rgb[1][k]-v)*mix).toString(16).padStart(2,'0')).join('');
    const left=X(Math.max(0,(i-.5)/80)),right=X(Math.min(1,(i+.5)/80));
    const top=freqY(Math.min(40,(j+.5)/2)),bottom=freqY(Math.max(0,(j-.5)/2));
    const cell=`M${point([left,top])}H${fmt(right)}V${fmt(bottom)}H${fmt(left)}Z`;
    byColor.set(color,(byColor.get(color)||'')+cell);
  }
  push(`<g id="frame-${i}" data-seconds="${i/80}">`);
  for(const [color,d] of byColor)push(`<path d="${d}" fill="${color}"/>`);
  push('</g>');
}
push('</g>');
line('slice-position',[X(.5),266],[X(.5),509],'#FFFFFF',2,'stroke-dasharray="6 5"');
push(`<circle id="peak-marker" cx="${X(.5)}" cy="${freqY(peakHz)}" r="6" fill="white" stroke="${ink}" stroke-width="2"/>`);
axes('frequency',266,509,[0,10,20,30,40],freqY);
vertical('frequency-unit','Frequency (Hz)',387.5);
horizontal('time',509,[0,.25,.5,.75,1],1,'Time (s)');
push('<rect id="scale" x="594" y="266" width="14" height="243" fill="url(#levels)"/>');
text('scale-unit','dB',601,250);
for(const [i,v] of [0,-12,-24,-36].entries())text('scale-'+i,String(v).replace('-','−'),617,272+i*81,'start');
push('</g>');
push('<g id="section">');
heading('c','Spectrum at 0.50 s',606);
for(const d of [-12,-24])line('grid'+d,[88,levelY(d)],[574,levelY(d)],'#CDD5DC',.9);
plot('spectrum',slice.map((d,j)=>[X(j/80),levelY(d)]),ink,2.5);
const dot=[X(peakHz/40),levelY(maximum)];
push(`<circle id="peak" cx="${dot[0]}" cy="${dot[1]}" r="5" fill="${accent}"/>`);
line('leader',[dot[0]+10,dot[1]-1],[dot[0]+52,dot[1]-9],accent,1.5);
text('peak-hz',peakHz+' Hz',dot[0]+61,dot[1]-3,'start',18,accent,true);
axes('decibels',638,790,[-36,-24,-12,0],levelY);
vertical('magnitude','Magnitude (dB)',714);
horizontal('bin',790,[0,10,20,30,40],40,'Frequency (Hz)');
push('</g></svg>');
const contract={publicationWidthMm:89,minBodyPt:6,minScriptPt:5,slides:[{
  nodes:{'peak-hz':'18 Hz','scale-unit':'dB','window-label':'250 ms Hann window','heading-c':'Spectrum at 0.50 s'},
  groups:['signal','spectrogram','section','samples'],nativeOnly:true,
}]};
await mkdir(out,{recursive:true});
await writeFile(join(out,'chirp.svg'),markup.join('\n')+'\n',{flag:'wx'});
await writeFile(join(out,'chirp.contract.json'),JSON.stringify(contract,null,2)+'\n',{flag:'wx'});
