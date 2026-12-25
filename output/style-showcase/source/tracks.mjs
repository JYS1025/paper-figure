/** Simulated equal-speed circular paths. The same track is used for both predictions. */
import assert from 'node:assert/strict';
import {canvas,range,deg,mix,W} from './drawing.mjs';
const {f,style,ink,colors,group,rect,circle,poly,line,text,save}=canvas('tracks',
 {width:1038,height:424,publicationWidthMm:183,font:'Arial',title:'Position errors for two simple motion forecasts',
  notes:'Simulation only. Sixteen circular paths have identical initial velocity and different curvature. The tracer field marks one final position and is not an uncertainty region. Shading in b spans the 25th to 75th percentiles. Panel c pairs the two errors on each path.'},
 'aurora-f4',{name:'Motion forecasts',font:'arial',note:'Cobalt circles indicate the estimated-turn forecast. Orange diamonds indicate a straight forecast. Use independent sequential colors for tracer concentration. Labels are enlarged to 8 pt at 183 mm.'});
const speed=Math.PI,duration=24,example=11,angles=[5,11,17,24,31,40,49,58,66,72,81,90,98,106,115,126];
const estimates=[18,-4,6,39,45,30,73,52,51,94,80,66,108,76,104,106];
const step=(turn,h)=>{
  const omega=turn*deg/duration;
  return omega===0?[speed*h,0]:[speed*Math.sin(omega*h)/omega,speed*(1-Math.cos(omega*h))/omega];
};
const dist=(p,q)=>Math.hypot(p[0]-q[0],p[1]-q[1]);
const simulate=(i,h)=>{
  const ref=step(angles[i],h),linear=step(0,h),turn=step(estimates[i],h);
  return {hour:h,ref,linear,turn,errors:[dist(ref,linear),dist(ref,turn)]};
};
const trials=angles.map((angle,i)=>({id:i+1,angle,estimated:estimates[i],series:range(25).map(h=>simulate(i,h))}));
function quantile(values,p){
  const v=values.slice().sort((a,b)=>a-b),t=(v.length-1)*p,k=Math.floor(t);
  return v[k]+(v[Math.ceil(t)]-v[k])*(t-k);
}
const bands=[0,1].map(j=>range(25).map(h=>[.25,.5,.75].map(q=>quantile(trials.map(r=>r.series[h].errors[j]),q))));
const selected=trials[example].series.at(-1);
const end=trials.map(r=>r.series.at(-1).errors);
assert.ok(dist(selected.ref,[48,48])<1e-10);
assert.equal(end.filter(([s,t])=>t<s).length,14);
assert.deepEqual(end[example].map(v=>+v.toFixed(2)),[55.27,14.94]);
assert.ok(trials.every(t=>t.series[0].errors.every(x=>x===0)));
const blue=colors.cobalt.accent,amber=colors.orange.accent,tones=[amber,blue],neutral='#50616C',grid='#D9E1E4';
const tag=(k,t,x,y,w,sz=8,o={})=>text(k,t,x,y,w,sz,{...o});
for(const [id,s,x,w] of [['a','One simulated track',5,292],['b','Error by lead time',455,265],['c','Error at 24 h',758,240]]){
  tag(id,id,x+8,16,16,9.5,{bold:true});
  tag(id+'-title',s,x+29,16,w,9.25,{bold:true,align:'left'});
}
const point=(id,j,x,y,size=5.5,halo=W)=>{
  if(j===0)poly([[x,y-1.17*size],[x+size*1.06,y],[x,y+1.17*size],[x-size*1.06,y]],amber,halo,1.2,id);
  else if(j===1)circle(x,y,size,blue,halo,1.35,id);
  else{circle(x,y,size,ink,W,1.9,id);circle(x,y,size*.39,W)}
};
const A={x:39,y:79,w:393,h:288};
const scale=A.w/120,origin=[A.x+scale*11,A.y+A.h-10*scale];
const loc=([x,y])=>[origin[0]+x*scale,origin[1]-y*scale];
const [cx,cy]=loc([48,48]);
tag('north','Northing (km)',A.x,55,145,8,{align:'left'});
const stops=['#FAFCFA','#D1ECE8','#86D2CB','#48A8B1','#347CA1','#2F5088','#262858'];
const shade=v=>{
  const t=v*(stops.length-1),i=Math.min(stops.length-2,Math.floor(t));return mix(stops[i],stops[i+1],t-i);
};
// Nested isoconcentration contours. Radius increases monotonically for each angle.
// The color key is independent of the prediction identities.
function contour(s){
  const r=32*Math.sqrt(1-s);
  return range(121).map(i=>{
    const a=2*Math.PI*i/120;
    const q=r*(1+.125*Math.sin(3*a-.18*r+.7)+.04*Math.cos(a+.1));
    return loc([48+q*Math.cos(a),48+.81*q*Math.sin(a)]);
  });
}
group('tracer',()=>{
  rect(A.x,A.y,A.w,A.h,stops[0]);
  for(const m of [0,20,40,60,80,100]){
    const x=loc([m,0])[0];line([[x,A.y],[x,A.y+A.h]],'#E2EBEC',.75);
  }
  for(const m of [0,20,40,60]){
    const y=loc([0,m])[1];line([[A.x,y],[A.x+A.w,y]],'#E2EBEC',.75);
  }
  for(const k of range(56))poly(contour(k/56),shade(k/56),'none',0,'contour-'+k);
  for(const k of [.2,.4,.6,.8])line(contour(k),k<.4?'#97D0CF':'#7EBECE',.88);
});
group('tracer-scale',()=>{
  const x=57,y=122,h=102,w=11;
  tag('field','Tracer',56,99,70,8,{align:'left'});
  for(const i of range(42))rect(x,y+h*i/42,w,h/42+.55,shade(1-i/41));
  rect(x,y,w,h,'none','#617880',.65);
  for(const k of [0,.5,1]){
    const yy=y+h*(1-k);
    line([[x+w,yy],[x+w+4,yy]],ink,.8);
    tag('level-label-'+Math.round(k*2),String(k),x+w+8,yy,36,7.9,{align:'left'});
  }
});
const xx=[0,20,40,60,80,100],yy=[0,20,40,60];
group('map-axes',()=>{
  rect(A.x,A.y,A.w,A.h,'none','#667A80',1);
  xx.forEach(m=>{
    const x=loc([m,0])[0];
    line([[x,367],[x,372]],ink,1);tag('east-'+m,''+m,x,383,34);
  });
  yy.forEach(m=>{
    const y=loc([0,m])[1];
    line([[A.x-5,y],[A.x,y]],ink,1);
    tag('north-'+m,''+m,28,y,26,8,{align:'right'});
  });
  tag('east','Easting (km)',A.x+A.w/2,409,188,8.5);
});
for(const [j,theta] of [[2,angles[example]],[1,estimates[example]],[0,0]]){
  group('path-'+j,()=>{
    const path=range(81).map(k=>loc(step(theta,k*.3)));
    line(path,W,5.8);
    line(path,tones[j]||ink,2.65,'trajectory-'+j,j===1);
    [12,24].forEach(h=>point('map-'+j+'-'+h,j,...loc(step(theta,h)),h===24?7.2:4.8));
  });
}
circle(...origin,5.6,ink,W,1.2,'origin');
tag('start','Start',74,312,58,8.1,{bold:true});
const annotate=(id,where,elbow,last,txt,x,y,w,color)=>{
  line([where,elbow,last],W,3.6);
  line([where,elbow,last],color,1.32);
  tag(id,txt,x,y,w,8.05,{bold:true,color});
};
annotate('truth',[cx+2,cy-10],[cx+25,99],[322,99],'Reference',374,99,104,ink);
const [hx,hy]=loc(selected.turn);
annotate('pred-turn',[hx+10,hy],[321,hy-4],[331,hy-4],'Turn model',382,hy-4,96,blue);
tag('pred-linear','Straight',368,334,84,8.2,{bold:true,color:amber});
// Marginal errors at each lead time. Linear interpolation of order statistics.
const bx=493,bw=235,rx=795,rw=232,baseY=367,top=79;
const yVal=v=>baseY-v*(baseY-top)/80,bVal=h=>bx+h/24*bw,rVal=d=>rx+d*rw/130;
for(const [x,w,id,caption] of [[bx,bw,'lead','Lead time (h)'],[rx,rw,'bend','Heading change (°)']]){
  group(id+'-axes',()=>{
    tag(id+'-unit','Position error (km)',x,55,w,8,{align:'left'});
    for(const v of [0,20,40,60,80]){
      const y=yVal(v);
      line([[x-5,y],[x+w,y]],v?grid:ink,v?.9:1.2);
      tag(id+'-y-'+v,String(v),x-11,y,28,8,{align:'right'});
    }
    line([[x,top],[x,baseY]],ink,1.15);
    for(const v of id==='lead'?[0,6,12,18,24]:[0,30,60,90,120]){
      const u=id==='lead'?bVal(v):rVal(v);
      line([[u,baseY],[u,baseY+5]],ink,1.1);
      tag(id+'-x-'+v,''+v,u,383,34);
    }
    tag(id+'-caption',caption,x+w/2,409,w+12,8.5);
  });
}
for(const j of [0,1]){
  group('distribution-'+j,()=>{
    const values=bands[j],q=t=>values.map((v,k)=>[bVal(k),yVal(v[t])]);
    poly([...q(0),...q(2).reverse()],mix(tones[j],W,.79),'none',0,'iqr-'+j);
    line(q(1),tones[j],2.8,'median-'+j,j===1);
    for(const h of [6,12,18,24])point('median-'+j+'-'+h,j,bVal(h),yVal(values[h][1]),5.6);
  });
}
group('forecast-key',()=>{
  for(const [i,k] of ['Straight','Turn model'].entries()){
    const y=105+25*i;
    line([[506,y],[543,y]],tones[i],2.45,undefined,!!i);
    point('key-'+i,i,524,y,5.6);
    tag(k.replace(' ',''),k,554,y,141,8.2,{align:'left'});
  }
  tag('summary','Median and IQR',505,160,188,8,{align:'left',color:neutral});
  tag('paths','16 tracks',505,180,150,8,{align:'left',color:neutral});
});
const markX=rVal(90);
rect(markX-9,top+1,18,baseY-top-2,'#F1F3F2','none',0,'selected-column');
for(const [i,r] of end.entries()){
  group('trial-'+(i+1),()=>{
    const x=rVal(angles[i]);
    line([[x,yVal(r[0])],[x,yVal(r[1])]],i===example?ink:'#919DA4',i===example?2.1:1.2);
    r.forEach((v,j)=>point('endpoint-'+i+'-'+j,j,x,yVal(v),i===example?6:4.6));
  });
}
line([[markX-9,yVal(end[example][0])],[markX-34,144],[markX-70,144]],ink,1.1);
tag('shown','Track in a',854,129,107,8.1,{bold:true});
await save({slides:[{nodes:{'a-title':'One simulated track','b-title':'Error by lead time','c-title':'Error at 24 h',paths:'16 tracks',
  'lead-caption':'Lead time (h)','bend-caption':'Heading change (°)',field:'Tracer',summary:'Median and IQR'},
  groups:['tracer','map-axes','path-0','path-1','path-2','distribution-0','distribution-1',...range(16).map(i=>'trial-'+(i+1))]}]},
 {kind:'Synthetic motion and tracer field. Straight forecast uses zero angular velocity. Turn model uses a supplied noisy estimate, without fitting.',speedKmH:speed,durationH:duration,shownTrack:example+1,
  errors:'Euclidean km, ordered [straight, estimated turn]. Quartiles use linear interpolation at p times (n−1).',angles:'Total heading change in degrees after 24 h',trials,bands});
console.log('24 h lower, median and upper quartiles',bands.map(b=>b.at(-1)));
