/** One numerical example, two editors. Usage: node coarsening.mjs OUT [svg|pptx|both] */
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {join} from 'node:path';
import {Figure} from '../scripts/figure.mjs';

const [folder,format='both']=process.argv.slice(2);
if(!folder||!['svg','pptx','both'].includes(format))throw Error('Supply an output directory and svg, pptx or both.');
const input=JSON.parse(await readFile(new URL('./coarsening.json',import.meta.url)));
const groups=Object.keys(input.communities);
const ids=Object.values(input.communities).flat().sort((a,b)=>a-b);
const membership=i=>groups.findIndex(g=>input.communities[g].includes(i));
const S=ids.map(i=>groups.map((_,k)=>Number(membership(i)===k)));
const adjacency=groups.map(()=>[0,0,0]);
for(const [i,j] of input.edges){
  adjacency[membership(i)][membership(j)]++;
  adjacency[membership(j)][membership(i)]++;
}
assert.deepEqual(adjacency,input.expectedAdjacency);
assert.equal(adjacency.flat().reduce((a,b)=>a+b),input.edges.length*2);

// A separately specified edge list and count table catch omissions or order mistakes.
const required={};
for(const i of ids){
  required[`v${i}`]=String(i);
  groups.forEach((g,k)=>{required[`s${i}${g}`]=input.communities[g].includes(i)?'1':'0';});
}
groups.forEach((a,i)=>groups.forEach((b,j)=>{required[`w${a}${b}`]=String(input.expectedAdjacency[i][j]);}));
for(const [a,b,count] of input.expectedLinks)required[`count${a}${b}`]=String(count);
const undirected=(from,to)=>({from,to,directed:false,dashed:false});
const contract={publicationWidthMm:177.8,minBodyPt:7.5,minScriptPt:5.5,slides:[{
  nodes:{...required,part1:'Input graph',part2:'Assignment',part3:'Pooled graph',formula:'STAS ='},
  groups:['assignment','adjacency'],members:{adjacency:['rowA','rowB','rowC']},
  edges:[...input.edges.map(([i,j])=>undirected('v'+i,'v'+j)),
         ...input.expectedLinks.map(([a,b])=>undirected('pool'+a,'pool'+b))],
}]};
const f=new Figure({width:1008,height:414,publicationWidthMm:177.8,
  title:'Graph coarsening by hard assignment',notes:input.description});
const ink='#152435',edge='#42566A',muted='#4E6270',white='#FFFFFF';
const colors=['#006F68','#AD4D1D','#56519F'];
const tints=['#DDF2ED','#FCEADD','#ECEBFA'];
const label=(id,text,cx,cy,w=48,pt=9,opts={})=>
  f.label(id,text,cx-w/2,cy-f.pt(pt)*.8,w,f.pt(pt)*1.6,{size:f.pt(pt),padY:0,color:ink,wrap:'none',...opts});
for(const [i,x,title] of [[1,4,'Input graph'],[2,389,'Assignment'],[3,642,'Pooled graph']]){
  label('letter'+i,'abc'[i-1],x+14,21,28,12,{bold:true});
  label('part'+i,title,x+136,21,200,10.5,{bold:true,align:'left'});
}

// Curved hulls partition the nodes. The letters retain membership in grayscale.
const regions=[
  [['M',30,93],['C',65,53,163,36,193,71],['C',213,94,190,190,154,229],['C',122,264,34,211,18,164],['Q',5,121,30,93],['Z']],
  [['M',201,191],['C',216,123,242,50,302,74],['C',353,93,379,205,352,253],['C',330,294,276,268,233,249],['Q',191,231,201,191],['Z']],
  [['M',44,305],['C',70,268,203,272,250,303],['C',301,336,255,390,186,393],['C',99,399,3,364,44,305],['Z']],
];
regions.forEach((d,k)=>f.path('hull'+groups[k],d,{fill:tints[k],color:'none'}));
const centers=[[65,128],[157,97],[120,199],[242,208],[275,113],[320,232],[222,340],[85,332]];
for(const i of ids){
  const [x,y]=centers[i-1];
  f.add('v'+i,String(i),x-19,y-19,38,38,{geometry:'ellipse',fill:white,stroke:colors[membership(i)],
    strokeWidth:f.pt(1),size:f.pt(9.5),color:ink,pad:0,padY:0});
}
for(const [a,b] of input.edges)f.connect(`edge${a}_${b}`,'v'+a,'v'+b,
  {directed:false,behind:true,color:edge,width:f.pt(.85),...(a===4&&b===5?{toSide:'bottomLeft'}:{})});
[[55,181],[324,157],[149,365]].forEach(([x,y],k)=>
  label('community'+groups[k],groups[k],x,y,40,10.5,{bold:true,color:colors[k]}));

// Use the same identifiers and hue order in all three views.
const cols=[465,506,547], rowNames=[];
groups.forEach((g,k)=>label('column'+g,g,cols[k],68,36,9,{bold:true,color:colors[k]}));
for(const [i,row] of S.entries()){
  const y=105+i*38;
  label(`id${i+1}`,String(i+1),420,y,36,8.5,{color:muted});
  const cells=row.map((v,k)=>{
    const id=`s${i+1}${groups[k]}`;
    f.add(id,v,cols[k]-19,y-17.5,38,35,{fill:v?colors[k]:'#F0F3F5',stroke:'none',pad:0,padY:0,
      size:f.pt(8.5),bold:!!v,color:v?white:muted});
    return id;
  });
  rowNames.push(f.group('sourceRow'+(i+1),[`id${i+1}`,...cells]));
}
f.group('assignment',[...groups.map(g=>'column'+g),...rowNames]);
label('assignmentSymbol',[{text:'S',italic:true}],560,21,30,10.5);

// Reveal each off-diagonal entry once. The diagonal stays in the matrix.
const pooled=[[711,104],[933,104],[822,218]];
for(const [i,[x,y]] of pooled.entries()){
  f.add('pool'+groups[i],groups[i],x-31,y-31,62,62,{geometry:'ellipse',fill:tints[i],stroke:colors[i],
    strokeWidth:f.pt(1),size:f.pt(12),color:colors[i],bold:true,pad:0,padY:0});
}
const countAt={AB:[822,78],AC:[740,175],BC:[904,175]};
for(const [i,a] of groups.entries())for(const [j,b] of groups.entries()){
  if(i>=j||!adjacency[i][j])continue;
  f.connect('link'+a+b,'pool'+a,'pool'+b,{directed:false,behind:true,color:edge,width:f.pt(.9*adjacency[i][j])});
  label('count'+a+b,String(adjacency[i][j]),...countAt[a+b],36,10,{bold:true});
}
const rows=[];
for(const [i,a] of groups.entries()){
  const cells=[];
  label('outCol'+a,a,834+i*47,273,40,8.5,{color:colors[i],bold:true});
  label('outRow'+a,a,782,307+i*34,32,8.5,{color:colors[i],bold:true});
  for(const [j,b] of groups.entries()){
    const id='w'+a+b;
    f.add(id,adjacency[i][j],812+j*47,291+i*34,44,32,{fill:i===j?tints[i]:'#F0F3F5',stroke:'none',
      size:f.pt(8.5),color:ink,pad:0,padY:0});
    cells.push(id);
  }
  rows.push(f.group('row'+a,cells));
}
f.group('adjacency',rows);
label('formula',[{text:'S',italic:true},{text:'T',superscript:true},{text:'AS',italic:true},' ='],700,341,115,10.5);
for(const ext of format==='both'?['svg','pptx']:[format]){
  console.log(await f.export(join(folder,'coarsening.'+ext),{contract}));
}
