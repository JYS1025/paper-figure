/** Keep token identity, sequence scope and training-only edges across both editors. */
import {readFile} from 'node:fs/promises';
import {join} from 'node:path';
import {Figure} from '../scripts/figure.mjs';
const [out,format='both']=process.argv.slice(2);
if(!out||!['svg','pptx','both'].includes(format))throw Error('Supply an output directory and svg, pptx or both.');
const contract=JSON.parse(await readFile(new URL('token-encoding.json',import.meta.url),'utf8'));
const mm=n=>n*96/25.4;
const f=new Figure({width:mm(178),height:mm(51),publicationWidthMm:178,
  title:'Token selection, shared encoding and auxiliary classification',
  notes:'Original positions 2, 4 and 5 are retained in that order. One shared encoder pass produces three outputs. Their mean is z, the inference output. Only during training, a separate classifier predicts the label from z and an auxiliary loss compares that prediction with the target label.'});
const pt=v=>f.pt(v);
const c={ink:'#162F40',muted:'#536675',frame:'#ABB8BF',gray:'#F3F5F6',white:'#FFFFFF',
  teal:'#00665C',pale:'#E2F3EE',light:'#EDF4F8',steel:'#355976',
  amber:'#8C400D',warm:'#FFF6EB',rust:'#B0551D',apricot:'#FADCB9'};
const base={size:pt(8.5),pad:0,padY:0,wrap:'none',stroke:c.steel,strokeWidth:pt(.75),fill:c.white,color:c.ink};
function box(name,label,x,y,w,h,style={}) {
  return f.add(name,label,mm(x-w/2),mm(y-h/2),mm(w),mm(h),{...base,...style});
}
function label(name,text,x,y,w,h,style={}) {
  return f.label(name,text,mm(x-w/2),mm(y-h/2),mm(w),mm(h),{wrap:'none',size:pt(8.5),bold:true,color:c.ink,...style});
}
const edge=(from,to,style={})=>f.connect(from+'-to-'+to,from,to,{width:pt(.9),color:c.ink,arrowWidth:'med',arrowLength:'med',fromSide:'right',toSide:'left',...style});
const variable=(letter,n)=>[{text:letter,italic:true},{text:String(n),subscript:true}];
const kept=[2,4,5], y=26.5;
const selected={size:pt(11.5),fill:c.teal,stroke:'none',color:c.white};
const excluded={size:pt(11.5),fill:c.gray,stroke:c.frame,strokeWidth:pt(.55),color:c.muted};
label('inputLabel','Input tokens',10.5,4.3,20.7,5);
for(let i=1;i<=6;i++)box('input'+i,variable('x',i),10.5,y+(i-3.5)*6.7,10.5,5.8,kept.includes(i)?selected:excluded);
f.group('inputTokens',Array.from({length:6},(_,i)=>'input'+(i+1)));
for(const [name,prefix,group,letter,x,title] of [
  ['sequence','kept','retainedTokens','x',30,'Retained'],
  ['states','encoded','encodedTokens','h',76,'Encoded']]){
  label(prefix+'Label',title,x,11,19,5,{color:c.teal});
  const bracket=prefix==='kept';
  if(bracket) {
    // A right bracket joins all three tokens without crossing any incoming arrow.
    box(name,null,x+6.75,y,.28,22.5,{stroke:'none',fill:c.teal});
    for(const k of [-1,1])box(name+(k<0?'Top':'Bottom'),null,x+5.9,y+k*11.11,1.98,.28,{stroke:'none',fill:c.teal});
  } else box(name,null,x,y,13.5,23.2,{stroke:c.teal,strokeWidth:pt(.7)});
  kept.forEach((i,j)=>box(prefix+i,variable(letter,i),x-(bracket ? .9 : 0),y+(j-1)*7.2,10.5,6,
    prefix==='kept'?selected:{...selected,fill:c.pale,color:c.teal}));
  f.group(group,[name,...kept.map(i=>prefix+i),...(bracket?[name+'Top',name+'Bottom']:[])]);
}
for(const i of kept)edge('input'+i,'kept'+i,{width:pt(.8),color:c.teal});
box('encoder',[{text:'Shared',bold:true,breakLine:true},{text:'encoder',bold:true,breakLine:true},
  {text:'One pass',size:pt(8.2),color:c.steel}],53,y,20,15,{geometry:'roundRect',fill:c.light,size:pt(9)});
box('mean','Mean\npooling',97.5,y,17.5,12,{geometry:'roundRect',fill:c.light,bold:true,size:pt(8.7)});
box('representation','z',116.5,y,10,10,{geometry:'ellipse',fill:c.ink,stroke:'none',italic:true,color:c.white,size:pt(15)});
label('outputLabel','Inference\noutput',116.5,13,18.5,9,{size:pt(8.3)});
edge('sequence','encoder');
edge('encoder','states');
edge('states','mean');
edge('mean','representation');
const eq=[{text:'z',italic:true},' = (',...variable('h',2),' + ',...variable('h',4),' + ',...variable('h',5),') / 3'];
label('averagingRule',eq,101.5,39,44,7,{size:pt(11),bold:false});
box('trainingBoundary',null,151.6,26.5,48.6,41,{stroke:c.rust,dashed:true,fill:c.warm,strokeWidth:pt(.8)});
label('trainingLabel','Training only',151.6,12.7,39,6,{size:pt(9.5),color:c.amber});
const head={stroke:c.rust,fill:c.white,color:c.amber,size:pt(8.2)};
box('classifier','Classifier',139.4,y,18,10,{...head,geometry:'roundRect',bold:true,fill:c.apricot});
box('prediction','Predicted\nlabel',163.7,y,18,10,head);
box('target','Target\nlabel',139.4,40,18,10,head);
box('loss','Auxiliary\nloss',163.7,40,18,10,{...head,geometry:'roundRect',bold:true,fill:c.apricot});
const train={color:c.amber,width:pt(.85)};
edge('representation','classifier',{...train,dashed:true});
edge('classifier','prediction',train);
edge('prediction','loss',{...train,fromSide:'bottom',toSide:'top'});
edge('target','loss',train);
f.group('trainingOnly',['trainingBoundary','trainingLabel','classifier','prediction','target','loss','classifier-to-prediction','prediction-to-loss','target-to-loss']);
for(const ext of format==='both'?['svg','pptx']:[format]){
  console.log(await f.export(join(out,'token-encoding.'+ext),{contract}));
}
