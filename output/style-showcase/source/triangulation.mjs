/** An orthographic three-camera toy problem, in arbitrary world units. */
import assert from 'node:assert/strict';
import {canvas,pi,deg,range,mix,W} from './drawing.mjs';
const {f,style,ink,colors,group,rect,circle,path,poly,line,text,arrow,save}=canvas('triangulation',
 {width:1008,height:430,publicationWidthMm:177.8,title:'Locating a beacon from three orthographic views',
  notes:'Synthetic illustration. Feature planes and score fields are schematic. The beacon coordinates and the back-projected rays use the same three orthographic cameras.'},
 'vggt-f2',{name:'Three views',note:'Apricot, leaf and sky identify the three cameras. A ring marks the beacon. Its image coordinates change with the view.'});
const add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),mul=(a,b)=>a.map(x=>x*b),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
const P=[0,0,2.2],sea='#72AEBC',deep='#397486',pale='#E0EAEF',grey='#52616D';
const cases=[[-60,3,.595,.307,4.0],[7,-3,.42,.345,6.6],[63,1,.51,.245,3.75]];
const cameras=cases.map(([yaw,pitch,u,v,depth],i)=>{
  const a=deg*yaw,t=deg*pitch,d=[Math.sin(a)*Math.cos(t),Math.cos(a)*Math.cos(t),Math.sin(t)];
  const ex=[Math.cos(a),-Math.sin(a),0],ey=[Math.sin(a)*Math.sin(t),Math.cos(a)*Math.sin(t),-Math.cos(t)];
  const origin=add(add(P,mul(d,depth)),add(mul(ex,(.5-u)*7.0),mul(ey,(.5-v)*4.4)));
  const project=X=>[.5+dot(sub(X,origin),ex)/7,.5+dot(sub(X,origin),ey)/4.4];
  assert.ok(Math.hypot(...sub(project(P),[u,v]))<1e-10);
  const pick=add(origin,add(mul(ex,(u-.5)*7),mul(ey,(v-.5)*4.4)));
  assert.ok(Math.hypot(...sub(sub(pick,mul(d,depth)),P))<1e-10);
  return {id:i+1,yaw,pitch,u,v,depth,d,ex,ey,origin,pick,project,paint:Object.values(colors)[i].fill};
});
// Intersect the first two lines, then verify against the held-out third view.
const [a,b,c]=cameras,delta=sub(b.pick,a.pick),cos=dot(a.d,b.d);
const s=(dot(delta,a.d)-cos*dot(delta,b.d))/(1-cos*cos);
const X=add(a.pick,mul(a.d,s));
assert.ok(Math.hypot(...sub(X,P))<1e-9&&Math.hypot(...sub(c.project(X),[c.u,c.v]))<1e-9);
const headers=[[10,'a','Input views',155],[210,'b','Feature maps',168],[400,'c','Peak scores',145],[564,'d','Ray intersection',235]];
headers.forEach(([x,k,t,w])=>{
  text(k,k,x+8,19,16,11.8,{bold:true});text(k+'-title',t,x+27,19,w,10.5,{align:'left',bold:true});
});
const rock=['#445C68','#6C8086','#93A29C','#607582','#324F5B','#A8AEA0'];
// The structure, cliffs and roof share the same world coordinates in all four drawings.
function island(view,theta,scale,hero=false){
  const T=(x,y,z)=>view([x,y,z]),curve=(pts,col,w)=>line(pts.map(p=>view(p)),col,w);
  const facet=(pts,col,edge='none',lw=0)=>poly(pts.map(p=>view(p)),col,edge,lw);
  const [cx,cy]=T(0,0,.02),base=scale*(hero?1.85:1.95);
  const top=hero?17:5;
  const coords=[[-1,-.4],[-.75,-.8],[-.47,-.83],[-.24,-1],[.08,-.9],[.47,-.77],[.58,-.84],[.89,-.31],[1,.2],[.81,.53],[.4,.91],[.18,.76],[-.26,.9],[-.51,.63],[-.9,.71],[-1.1,.16]];
  const edge=coords.map(([x,y])=>[cx+base*x,cy+y*top]);
  poly(edge.map(([x,y])=>[cx+(x-cx)*1.08,cy+(y-cy)*1.15+top*.4]),hero?'#C7DCDF':'#D5F1F0');
  poly(edge,rock[0]);
  const ridge=edge.map(([x,y],i)=>[cx+.75*(x-cx),cy-0.32*scale+Math.sin(i*7)*scale*.075+(y-cy)*.66]);
  poly(ridge,'#87977D');
  for(let i=0;i<edge.length;i++){
    const j=(i+1)%edge.length;
    if(i<7)continue;
    poly([edge[i],edge[j],ridge[j]],rock[i%6]);
    poly([edge[i],ridge[i],ridge[j]],rock[(i+3)%6]);
  }
  // Two offset gables rotate with the view.
  function cottage(x,y){
    const z=.32,w=.43,d=.32,h=.49;
    const front=[[x-w,y+d,z],[x+w,y+d,z],[x+w,y+d,z+h],[x-w,y+d,z+h]];
    const sign=Math.sign(Math.sin(theta))||1,U=x+sign*w;
    facet(front,'#F8E6C6','#685F50',.5);
    facet([[U,y-d,z],[U,y+d,z],[U,y+d,z+h],[U,y,z+h+.22],[U,y-d,z+h]],'#BEAB8C','#766657',.45);
    facet([[x-w-.07,y+d+.04,z+h],[x+w+.07,y+d+.04,z+h],[x+w+.07,y,z+h+.24],[x-w-.07,y,z+h+.24]],'#B44633','#70362E',.55);
    for(const dx of [-.27,.05,.28])curve([[x+dx,y+d,z+.19],[x+dx,y+d,z+.36]],'#364E58',.084*scale);
  }
  cottage(-.91,-.035);
  // Tapered tower, with the light centered at the camera target.
  const A=[Math.cos(theta),-Math.sin(theta),0];
  const wall=(u,z)=>view(add([0,0,z],mul(A,u)));
  function band(z0,z1,w0,w1,col,shade){
    poly([wall(-w0,z0),wall(w0,z0),wall(w1,z1),wall(-w1,z1)],col,'#49555A',hero?.64:.43);
    poly([wall(.04,z0),wall(w0,z0),wall(w1,z1),wall(.04,z1)],shade);
  }
  band(.32,.89,.398,.347,'#FCF7E5','#CBD3D0');
  band(.89,1.34,.347,.30,'#D94E3D','#A6322C');
  band(1.34,1.88,.30,.25,'#FEFBEA','#D3D9D2');
  band(1.88,1.98,.39,.39,'#30424B','#263542');
  band(1.98,2.43,.225,.225,'#FAE3A3','#F8BF5B');
  const [lx,ly]=view(P);
  circle(lx,ly,.127*scale,'#FFF5C6');
  for(const u of [-.22,.22])line([wall(u,1.98),wall(u,2.43)],'#283F48',scale*.045);
  poly([wall(-.34,2.43),wall(.34,2.43),wall(0,2.70)],'#D95236','#593933',.7);
  poly([wall(.34,2.43),wall(0,2.70),wall(0,2.43)],'#963932');
  line([wall(0,2.69),wall(0,2.86)],'#33414A',scale*.035);
  for(const z of [.54,1.53]){
    let u=.17*Math.sin(theta+.7);
    line([wall(u,z),wall(u,z+.15)],'#2B4656',scale*.089);
  }
  if(hero){
    for(const u of [-.38,-.27,.27,.38])line([wall(u,1.94),wall(u,2.09)],'#213D4A',1.12);
    for(const h of [-1,1])line([wall(.23*h,2.09),wall(.39*h,2.09)],'#213D4A',1);
    for(let i=0;i<15;i++){
      const x=-1.55+.202*i;
      curve([[x,.42,.28],[x,.42,.39+.08*Math.sin(i*.75)]],'#778667',1.4);
    }
  }
}
function scene(cam,x,y,w,h){
  const a=deg*cam.yaw,proj=q=>{const [u,v]=cam.project(q);return [x+w*u,y+h*v]};
  const Y=y+h*.59;
  rect(x,y,w,h,'#C7E3ED');
  rect(x,y+.21*h,w,h*.42,'#D6EBF0');
  rect(x,y+.41*h,w,h*.24,'#F8EDD8');
  const ridge=range(17).map(i=>[x+w*i/16,Y-h*(.10+.052*Math.cos(1.1*i+cam.id)+.045*Math.sin(i*.64+cam.id))]);
  poly([[x,Y],...ridge,[x+w,Y]],'#A8C2C6');
  const cape=range(13).map(i=>[x+w*i/12,Y-h*(.05+.028*Math.sin(i+cam.id)+.022*Math.cos(.6*i))]);
  poly([[x,Y],...cape,[x+w,Y]],'#71999E');
  rect(x,Y,w,y+h-Y,sea);rect(x,Y+h*.2,w,h*.21,'#5394A5');
  for(let k=0;k<13;k++){
    let u=x+4+(k*41+cam.id*5)%(w-24),v=Y+4+(k*7)%(h*.365);
    line([[u,v],[u+8+4*Math.cos(k),v]],k%3?'#BDE0E1':deep,k%2?.85:1.3);
  }
  const bx=x+(cam.id===2?.78:.22)*w,by=y+h*.23;
  for(const [dx,dy] of [[0,0],[9,-6]]){
    const p=bx+dx,q=by+dy;
    line([[p-4,q-2],['Q',p-1,q-2,p,q],['Q',p+1,q-2,p+4,q-2]],'#57747C',.85);
  }
  island(proj,a,w/7);
  rect(x,y,w,h,'none',ink,1.05);
  rect(x+4,y+4,20,20,cam.paint,ink,1.1,'camera-'+cam.id);
  text('camera-id-'+cam.id,''+cam.id,x+14,y+14,18,8.2,{bold:true});
  const [u,v]=proj(P);
  circle(u,v,6.8,'none',W,3.4);circle(u,v,6.8,'none',ink,1.5);
}
const rows=[99,225,351];
for(const [i,cam] of cameras.entries()){
  const y=rows[i],k=cam.id,col=cam.paint;
  group('view-'+k,()=>scene(cam,8,y-52,165,104));
  arrow([[183,y],[211,y]],ink,1.65,8);
  group('features-'+k,()=>{
    const q=(u,v,d=0)=>[218+u*97+14*d,y-44+14*u+78*v-5*d];
    for(const d of [2,1,0]){
      poly([q(0,0,d),q(1,0,d),q(1,1,d),q(0,1,d)],mix(col,W,d*.24),ink,1.15);
      for(const j of [1,2,3])line([q(0,j/4,d),q(1,j/4,d)],mix(col,ink,.45),.8);
    }
    for(const x of range(6)){
      for(const r of range(4)){
        const val=Math.exp(-5*((cam.u-(x+.5)/6)**2+(cam.v-(r+.5)/4)**2));
        const paint=mix(col,W,Math.min(.77,.09+.51*(1-val)+.17*Math.sin(4*x+3*r+k)));
        poly([q(x/6,r/4),q((x+1)/6,r/4),q((x+1)/6,(r+1)/4),q(x/6,(r+1)/4)],paint,mix(col,ink,.50),.74);
      }
    }
    poly([q(0,0),q(1,0),q(1,1),q(0,1)],'none',ink,1.25);
  });
  arrow([[353,y],[384,y]],ink,1.65,8);
  group('scores-'+k,()=>{
    const x0=395,y0=y-43.5,w=139,h=87;
    const levels=range(10).map(()=>[]);
    for(const r of range(10))for(const j of range(16)){
      const dx=(j+.5)/16-cam.u,dy=(r+.5)/10-cam.v;
      const v=Math.exp(-((dx-.08*dy)**2/.028+dy*dy/.076));
      const m=Math.round(9*v),x=x0+j*w/16,y=y0+r*h/10;
      levels[m].push(['M',x,y],[x+w/16-.34,y],[x+w/16-.34,y+h/10-.34],[x,y+h/10-.34],['Z']);
    }
    for(const [m,pts] of levels.entries())if(pts.length)path(pts,m<6?mix('#F2F4F5',col,m/5):mix(col,ink,(m-5)/4),'none',0,true);
    rect(x0,y0,w,h,'none','#8599A5',.84);
    const x=x0+w*cam.u,z=y0+h*cam.v;
    circle(x,z,6.6,'none',W,2.25,'peak-'+k);
    circle(x,z,1.8,W);
    text('peak-tag-'+k,[{text:'p',italic:true},{text:String(k),subscript:true}],x0+15,y0+h-16,28,9.7,{bold:true});
  });
}
line([[549,44],[549,411]],'#C3CDD0',1.2);
// A separate oblique view of the scene shows how ray directions constrain the same point.
const ca=deg*33,scale=52,world=([x,y,z])=>[777+scale*x,117+scale*(y*Math.sin(ca)-(z-2.2)*Math.cos(ca))];
group('reference-grid',()=>{
  const q=(s,t)=>world([(s-t)*.7071,(s+t)*.7071,0]);
  for(const t of range(9).map(i=>(i-4)*.57)){
    line([q(-2.28,t),q(2.28,t)],'#DCE5E6',.98);
    line([q(t,-2.28),q(t,2.28)],'#DCE5E6',.98);
  }
});
group('reconstructed-scene',()=>island(world,0,scale,true));
const [px,py]=world(P);
for(const cam of cameras){
  group('projection-'+cam.id,()=>{
    const {pick,ex,ey,u,v,id,paint:col}=cam;
    const dir=mix(ink,col,.63),shrink=.247;
    const q=(i,j)=>world(add(pick,mul(add(mul(ex,7*(i-u)),mul(ey,4.4*(j-v))),shrink)));
    const [x,y]=q(u,v);
    const plane=[q(0,0),q(1,0),q(1,1),q(0,1)];
    poly(plane,mix(col,W,.56),dir,1.65,'plane-'+id);
    for(const j of [.25,.5,.75]){
      line([q(j,0),q(j,1)],mix(col,ink,.16),.8);
      line([q(0,j),q(1,j)],mix(col,ink,.16),.8);
    }
    line([[px,py],[x,y]],W,5.25);
    line([[px,py],[x,y]],dir,2.7,'ray-'+id,id===2);
    circle(x,y,5,ink,W,1.4);
    const loc=id===2?[x+68,y+10]:[x-5,y+65];
    text('plane-tag-'+id,[{text:'p',italic:true},{text:String(id),subscript:true}],loc[0],loc[1],48,10.5,{bold:true});
  });
}
circle(px,py,8,ink,W,2.3);circle(px,py,2.9,W);
line([[px+10,py-8],[px+48,py-48],[931,py-48]],ink,1.1);
text('point-name','Beacon X',881,54,118,10.2,{italic:true,bold:true});
const pt=[591,352];
for(const [name,end,loc] of [['x',[630,352],[642,352]],['y',[575,376],[571,388]],['z',[591,318],[591,306]]]){
  arrow([pt,end],grey,1.25,6);text('axis-'+name,name,...loc,18,8.6,{italic:true,color:grey});
}
text('world-coords','X = (0, 0, 2.2)',797,402,240,10.4,{italic:true});
await save({slides:[{nodes:{'a-title':'Input views','b-title':'Feature maps','c-title':'Peak scores','d-title':'Ray intersection','world-coords':'X = (0, 0, 2.2)'},
  groups:['view-1','view-2','view-3','projection-1','projection-2','projection-3','reconstructed-scene'],
  fills:{'camera-1':'#F4B183','camera-2':'#A9D18E','camera-3':'#9DC3E6'}}]},
 {kind:'Synthetic orthographic cameras. Camera-dependent backgrounds and feature planes are illustrative.',coordinates:'Inputs use normalized (u,v) from upper left. X is in arbitrary model units.',target:P,triangulated:X,cameras});
