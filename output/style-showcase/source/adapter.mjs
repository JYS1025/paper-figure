/** One simultaneous gradient step on both factors of a rank-one residual. */
import {canvas,range,mix,W} from './drawing.mjs';
import assert from 'node:assert/strict';
const {f,style,ink,colors,group,rect,circle,line,path,poly,text,save}=canvas('adapter',
 {width:1008,height:384,publicationWidthMm:177.8,font:'Courier New',title:'How a rank-one branch changes a frozen linear map',
 notes:'Illustrative calculation. With an identity backbone and b initialized to zero, the first step updates b alone. Both factors are trainable. The loss is half the squared error.'},
 'flamingo-f3',{name:'Rank-one adapter',note:'Blue marks frozen weights, lilac marks the two trainable factors. Signed entries of the update use a separate diverging color scale. Courier New is used for a portable fixed-width fallback.'});
const x=[2,1,1,0],t=[4,-1,2,-1],a=[1,-1,0,1],b=[0,0,0,0],eta=.5,idx=range(4);
const dot=(a,b)=>a.reduce((r,v,i)=>r+v*b[i],0),base=idx.map(i=>idx.map(j=>+(i===j)));
const z=dot(a,x),y=base.map((r,i)=>dot(r,x)+b[i]*z),r=y.map((v,i)=>v-t[i]);
const da=x.map(v=>v*dot(b,r)),db=r.map(v=>v*z);
const A=a.map((v,i)=>v-eta*da[i]),B=b.map((v,i)=>v-eta*db[i]);
const change=B.map(v=>A.map(q=>v*q||0));
const Y=base.map((v,i)=>dot(v,x)+dot(change[i],x)),loss=p=>.5*p.reduce((u,v,i)=>u+(v-t[i])**2,0);
assert.equal(z,1);assert.deepEqual(a,A);assert.deepEqual(Y,[3,0,1.5,-.5]);
assert.deepEqual([loss(y),loss(Y)],[5,1.25]);
assert.deepEqual(change[2],[.5,-.5,0,.5]);
const num=n=>String(n).replace('-','−');
const border='#9DAAB5',fixed=colors.frozen.fill,lav=colors.learned.fill,light=colors.container.fill;
const plum='#7043A1',navy='#274D75',warm='#C35630',grey='#54616E',font='Arial',math='Times New Roman';
const label=(key,str,x,y,w,size=8.3,opts={})=>text(key,str,x,y,w,size,{...opts});
const it=s=>({text:s,italic:true,font:math}),sub=s=>({text:s,subscript:true,font:math}),sup=s=>({text:s,superscript:true,font:math});
const variable=(key,parts,x,y,w=50)=>text(key,parts,x,y,w,10.4,{font:math,italic:false});
const names=[['a','Initial forward pass',7],['b','Rank-one update',501],['c','Output shift',789]];
for(const [letter,title,x] of names){
  text(letter,letter,x+9,17,18,11.3,{bold:true});
  label(letter+'-title',title,x+30,17,letter==='a'?340:letter==='b'?230:180,9.7,{bold:true,align:'left'});
}
line([[487,36],[487,365]],'#CCD6DC',1);
function lock(cx,cy){
  path([[cx-5,cy],['L',cx-5,cy-3],['C',cx-5,cy-12,cx+5,cy-12,cx+5,cy-3],[cx+5,cy]],'none',navy,2.5);
  rect(cx-8,cy-2,16,12,navy);circle(cx,cy+2,1.74,W);line([[cx,cy+2],[cx,cy+6]],W,1);
}
function matrix(key,values,xx,yy,cw,ch,paint,bound=ink,pt=8.2){
  const width=cw*values[0].length,height=ch*values.length;
  const x0=xx-width/2,y0=yy-height/2;
  group(key+'-cells',()=>{
    rect(x0,y0,width,height,W,'none',0,key);
    for(const [i,row] of values.entries()){
      for(const [j,v] of row.entries()){
        const id=key+'-'+i+j,fill=paint(v,i,j);
        rect(x0+cw*j,y0+ch*i,cw,ch,fill,'none',0,id);
        label(id+'-value',num(v),x0+cw*(j+.5),y0+ch*(i+.5),cw-.6,pt,{color:v===0?'#455469':ink,bold:v!==0});
      }
    }
    for(let i=1;i<values.length;i++)line([[x0,y0+i*ch],[x0+width,y0+i*ch]],mix(bound,W,.38),.92);
    for(let j=1;j<values[0].length;j++)line([[x0+j*cw,y0],[x0+j*cw,y0+height]],mix(bound,W,.38),.92);
    rect(x0,y0,width,height,'none',bound,1.25);
  });
}
const col=v=>v.map(x=>[x]);
matrix('input',col(x),26,177,32,25,()=>W);
matrix('output',col(y),452,177,32,25,()=>W);
variable('input-label',[it('x')],26,110,30);variable('output-label',[it('y'),sub('0')],452,110,36);
matrix('fixed',base,232,106,23,23,v=>v?fixed:light,navy,8);
group('backbone-title',()=>{lock(191,43);label('frozen-label','Frozen W',250,43,105,8.4,{bold:true,color:navy})});
circle(78,177,3.8,ink,'none',0,'split');
f.add('sum','+',382,163,28,28,{fill:W,stroke:ink,strokeWidth:1.6,geometry:'ellipse',font,size:f.pt(11),pad:0,padY:0,bold:true,color:ink,wrap:'none'});
matrix('factor-a',[a],163,257,29,28,()=>lav,plum);
matrix('factor-b',col(b),324,257,32,22,()=>lav,plum);
variable('factor-a-label',[it('a'),sup('T')],163,223,60);
variable('factor-b-label',[it('b'),sub('0')],324,193);
f.add('activation','1',248,243,28,28,{geometry:'ellipse',fill:W,stroke:plum,strokeWidth:1.65,pad:0,padY:0,size:f.pt(8.4),color:plum,bold:true});
variable('activation-label',[it('z')],262,223,40);
const link=(key,from,to,extra={})=>f.connect(key,from,to,{color:ink,width:1.58,arrowWidth:'sm',arrowLength:'sm',...extra});
link('read','input','split',{directed:false});
link('base-in','split','fixed',{kind:'elbow',fromSide:'top',toSide:'left'});
link('base-out','fixed','sum',{kind:'elbow',fromSide:'right',toSide:'top'});
link('down','split','factor-a',{kind:'elbow',fromSide:'bottom',toSide:'left'});
link('squeeze','factor-a','activation');link('expand','activation','factor-b');
link('residual','factor-b','sum',{kind:'elbow',fromSide:'right',toSide:'bottom'});
link('write','sum','output');
variable('base-signal',[it('Wx')],330,88,50);
variable('adapter-signal',[it('b'),sub('0'),it('z')],359,237,40);
group('trainable-label',()=>{
  line([[105,307],[105,314],[341,314],[341,307]],plum,1.2);
  rect(136,301,175,26,W);
  label('tunable','Trainable factors',223,313,163,8,{color:plum,bold:true});
});
variable('expression',[it('y'),' = ',it('Wx'),' + ',it('b'),' (',it('a'),sup('T'),it('x'),')'],237,355,355);
// B displays the factors and their outer product, not the full W.
const cx=666,cy=200,cell=48;
variable('b-header',[it('b'),sub('1')],538,72,50);
variable('a-header',[it('a'),sup('T')],666,43,80);
matrix('learned-b',col(B),538,cy,48,cell,()=>lav,plum,8.2);
matrix('learned-a',[A],cx,72,cell,32,()=>lav,plum,8.2);
const signed=v=>v===0?'#F4F6F7':mix(W,v>0?'#43B5AD':'#EB8866',Math.abs(v)*.90);
matrix('delta',change,cx,cy,cell,cell,signed,'#657583',8.75);
variable('outer-product',['Δ',it('W'),' = ',it('b'),sub('1'),it('a'),sup('T')],645,326,255);
variable('step-rule',[it('b'),sub('1'),' = 0.5 (',it('t'),' − ',it('y'),sub('0'),')'],645,355,252);
// Paired locations are keyed by row, so the four rows match the matrix exactly.
const xx=v=>817+(v+1)*33.5;
const mark=(key,kind,u,v)=>{
  if(kind===0)circle(u,v,5.5,W,ink,1.8,key);
  if(kind===1)circle(u,v,6.55,plum,W,1,key);
  if(kind===2)poly([[u,v-7.7],[u+7.7,v],[u,v+7.7],[u-7.7,v]],warm,W,1.15,key);
};
group('point-key',()=>{
  for(const [k,u,name] of [[0,800,'Before'],[1,900,'After'],[2,800,'Target t']]){
    const v=k===2?85:58;
    mark('keypoint-'+k,k,u,v);label('keyname-'+k,name,u+13,v,76,8.1,{align:'left',font});
  }
});
for(let tick=-1;tick<=4;tick++){
  const X=xx(tick);
  line([[X,104],[X,296]],tick===0?'#94A3AE':'#E0E6E8',tick===0?1.25:.85);
  label('tick-'+(tick+1),num(tick),X,312,28,8);
}
for(const j of idx){
  const row=cy+(j-1.5)*cell;
  group('coordinate-'+j,()=>{
    text('coordinate-label-'+j,''+(j+1),787,row,20,8,{color:grey,font});
    line([[xx(y[j]),row],[xx(t[j]),row]],'#96A5B0',2);
    [y,Y,t].forEach((q,i)=>mark('point-'+j+'-'+i,i,xx(q[j]),row));
  });
}
line([[806,296],[996,296]],ink,1.35);
label('loss','Loss  5 → 1.25',892,355,220,9,{bold:true});
await save({slides:[{nodes:{'frozen-label':'Frozen W',tunable:'Trainable factors',activation:'1',sum:'+',loss:'Loss  5 → 1.25','delta-00-value':'1','delta-03-value':'1','delta-21-value':'−0.5','delta-32-value':'0'},
 edges:[{from:'input',to:'split',directed:false},['split','fixed'],['fixed','sum'],['split','factor-a'],['factor-a','activation'],['activation','factor-b'],['factor-b','sum'],['sum','output']],
 groups:['fixed-cells','factor-a-cells','factor-b-cells','delta-cells','point-key'],
 fills:{'fixed-00':'#6D9EEB','factor-a-00':'#E6D6FF','factor-b-00':'#E6D6FF'}}]},
 {kind:'Worked example of one simultaneous gradient step. Loss is one half the sum of squared residuals.',x,target:t,eta,W:base,initial:{a,b,y,loss:loss(y)},gradients:{da,db},step1:{a:A,b:B,y:Y,loss:loss(Y)},deltaW:change});
