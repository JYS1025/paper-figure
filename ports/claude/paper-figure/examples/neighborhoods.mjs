/** Compare matched spatial neighborhoods in SVG and native PowerPoint. Coordinates in m. */
import {readFile} from 'node:fs/promises';
import {join} from 'node:path';
import assert from 'node:assert/strict';
import {Figure} from '../scripts/figure.mjs';

const [out, format='both']=process.argv.slice(2);
if(!out||!['svg','pptx','both'].includes(format))throw Error('Use neighborhoods.mjs OUT svg|pptx|both');
const src=JSON.parse(await readFile(new URL('neighborhoods.json',import.meta.url)));
const {queries,samples,radiusM,count,expected}=src;
const entries=Object.entries(samples), ids=Object.keys(queries);
const modes=['fixed','nearest'], scale=16, stride=520;
const pos=(panel,[x,y])=>[128+panel*stride+scale*x,159-scale*y];
const ink='#163344', line='#607887', gray='#80929C', teal='#00695F', white='#FFFFFF';
const f=new Figure({title:'Which samples belong to a spatial neighborhood?',notes:src.note,
  width:1008,height:382,publicationWidthMm:177.8,font:'Arial'});
const label=(id,text,x,y,w,size,options={})=>f.label(id,text,x-w/2,y-16,w,32,
  {size:f.pt(size),padY:0,color:ink,wrap:'none',...options}).name;
const disk=(id,x,y,r,fill,stroke,sw,text=null)=>f.add(id,text,x-r,y-r,2*r,2*r,
  {geometry:'ellipse',size:f.pt(8),bold:true,color:white,fill,stroke,strokeWidth:f.pt(sw),pad:0,padY:0,wrap:'none'}).name;
const nodes={}, fills={}, members={};
const groups=[];
for(const [i,mode] of modes.entries()){
  const children=[], fields=[], points=[], targets=[], kept=new Set(), offset=i*stride;
  const heading=i?'Four nearest neighbors':'Fixed radius of 5 m';
  children.push(label(mode+'Letter',i?'b':'a',offset+17,19,26,12,{bold:true}),
                label(mode+'Title',heading,offset+235,19,400,11,{bold:true,align:'left'}));
  for(const id of ids){
    const [qx,qy]=queries[id];
    const ranked=entries.map(([key,[x,y]])=>({key,dist:Math.hypot(x-qx,y-qy)})).sort((a,b)=>a.dist-b.dist);
    const radius=i?ranked[count-1].dist:radiusM;
    const selected=ranked.filter(z=>z.dist<=radius);
    assert.deepEqual(selected.map(x=>x.key).sort(),expected[mode][id]);
    if(i)assert.ok(Math.abs(radius-expected.nearestRadiusM[id])<1e-9);
    selected.forEach(z=>kept.add(z.key));
    const [cx,cy]=pos(i,queries[id]);
    fields.push(disk(mode+'Field'+id,cx,cy,radius*scale,'#E9F4F1','#47877F',.75));
    const txt=i?`${+radius.toFixed(3)} m radius`:`${selected.length} neighbors`;
    children.push(label(mode+'Summary'+id,txt,cx,305,205,9,{bold:true}));
  }
  // Reuse the same locations in both views. A boundary passes through the
  // outer sample's center for k nearest. Selected markers stay on top.
  for(const [key,point] of entries){
    const selected=kept.has(key), name=mode+'_'+key, [cx,cy]=pos(i,point);
    points.push(disk(name,cx,cy,selected?7.4:5.4,selected?teal:white,selected?white:gray,.9));
    fills[name]=ids.some(id=>expected[mode][id].includes(key))?teal:white;
  }
  for(const id of ids){
    const [x,y]=pos(i,queries[id]);
    targets.push(disk(mode+'Query'+id,x,y,15.5,ink,white,.8,id));
    nodes[mode+'Query'+id]=id;
  }
  children.push(f.group(mode+'Fields',fields),f.group(mode+'Samples',points),f.group(mode+'Queries',targets));
  members[mode+'Samples']=entries.map(([key])=>mode+'_'+key);
  groups.push(f.group(mode+'Panel',children));
}
f.path('between',[[504,5],[504,318]],{color:'#BCCBD0',width:f.pt(.5)});
f.path('aboveKey',[[6,331],[1002,331]],{color:'#BCCBD0',width:f.pt(.5)});
const key=[
  disk('querySymbol',23,356,9,ink,ink,.5),
  label('queries','Query locations A and B',145,356,210,8,{align:'left'}),
  disk('selectedSymbol',270,356,7.4,teal,white,.9),
  label('inside','Selected',327,356,84,8,{align:'left'}),
  disk('otherSymbol',398,356,5.4,white,gray,.9),
  label('outside','Other samples',480,356,133,8,{align:'left'}),
  label('origin','Synthetic example',714,356,168,8,{color:line,italic:true}),
  f.path('scaleBar',[[860,350],[860,360],[860+5*scale,360],[860+5*scale,350]],{color:ink,width:f.pt(1.2)}).name,
  label('scale','5 m',971,356,54,8),
];
f.group('legend',key);
Object.assign(nodes,{fixedSummaryA:'8 neighbors',fixedSummaryB:'2 neighbors',
  nearestSummaryA:'3 m radius',nearestSummaryB:'7 m radius',scale:'5 m'});
const contract={publicationWidthMm:177.8,minBodyPt:7.8,slides:[{
  nodes,fills,groups:[...groups,'legend'],members,nativeOnly:true,edges:[],exactEdges:true,
}]};
for(const ext of format==='both'?['svg','pptx']:[format]){
  await f.export(join(out,'neighborhoods.'+ext),{contract});
}
