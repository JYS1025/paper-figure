/** Reuse one style receipt in editable SVG and native PowerPoint. All scores are synthetic. */
import {join} from 'node:path';
import {Figure} from '../scripts/figure.mjs';
import {specimen} from '../scripts/style-core.mjs';
import {loadStyle,figureStyle} from '../scripts/styles.mjs';

const [input,out,format='svg',installedFamily]=process.argv.slice(2);
if(!out||!['svg','pptx','both'].includes(format))throw Error('Supply ID_OR_JSON NEW_FOLDER [svg|pptx|both] [installed typeface]');
const style=loadStyle(input),f=new Figure({width:504,height:216,publicationWidthMm:88.9,
  title:'Ranking four synthetic scores',notes:'The same four IDs sorted by decreasing score.'});
const look=figureStyle(f,style,installedFamily);
const families=Object.keys(style.palette.colors);
for(const op of specimen(style)){
  const {id,x,y}=op;
  if(op.kind==='line'){
    f.path(id,[[x*2,y*2],[op.x2*2,op.y2*2]],look.line(op.pen));
  }else if(op.kind==='box'){
    const family=families['ABCD'.indexOf(id.at(-1))];
    const paint=family?look.box(family):{...op.color,strokeWidth:f.pt(style.lines.roles.module.pt)};
    f.add(id,null,x*2,y*2,op.w*2,op.h*2,paint);
  }else{
    const w={heading:124,panel:24,cell:44,key:44}[op.role];
    f.label(id,op.value,x*2-w/2,y*2-15,w,30,{...look.type(op.role),color:op.ink,padY:0,wrap:'none'});
  }
}
const nodes={a:'a',b:'b',set:'Input',rank:'Ranked'};
for(const [id,value] of Object.entries({A:'2',B:'5',C:'1',D:'4'})){
  for(const side of ['before','after']){
    nodes[side+'-'+id+'-id']=id;
    nodes[side+'-'+id+'-value']=value;
  }
}
// Keep the independent small-type check active, including for compact presets.
const contract={minBodyPt:7.5,slides:[{nodes}]};
for(const ext of format==='both'?['svg','pptx']:[format]){
  await f.export(join(out,'style-proof.'+ext),{contract});
}
