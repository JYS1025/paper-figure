/**
 * Optional, dependency-free scene for editable SVG and PowerPoint.
 * All geometry is CSS px. A stand-alone SVG can also be authored directly.
 */
import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
import {isDeepStrictEqual} from 'node:util';
import {python} from './runtime.mjs';

const here=path.dirname(fileURLToPath(import.meta.url));
function paint(value,allowNone=true){
  if(value==='none'&&allowNone)return value;
  if(typeof value!=='string'||!/^#?[0-9a-f]{6}$/i.test(value))
    throw new Error(`Use a six-digit RGB color: ${value}`);
  return '#'+value.replace('#','');
}
function validateText(style,id) {
  if(!Number.isFinite(style.fontSize)||style.fontSize<=0||!style.typeface)
    throw new Error(`Invalid font in ${id}`);
  if(style.subscript&&style.superscript)throw new Error(`Conflicting baselines in ${id}`);
  style.color=paint(style.color,false);
}
const d=Math.SQRT1_2;
const sites={
  top:[0,-1], left:[-1,0], bottom:[0,1], right:[1,0],
  topLeft:[-d,-d], bottomLeft:[-d,d], bottomRight:[d,d], topRight:[d,-d],
};
function port(shape,peer,side) {
  const [x,y,w,h]=shape.bounds, [px,py,pw,ph]=peer.bounds;
  const dx=px+pw/2-(x+w/2), dy=py+ph/2-(y+h/2);
  const choices=Object.keys(sites).slice(0,shape.geometry==='ellipse'?8:4);
  if(side==='auto') {
    const score=k=>dx/w*sites[k][0]+dy/h*sites[k][1];
    side=choices.reduce((a,b)=>score(b)>score(a)?b:a);
  }
  if(!choices.includes(side)) throw new Error(`Unknown connector side ${side} for ${shape.name}`);
  const [sx,sy]=sites[side];
  return {side,point:[x+(1+sx)*w/2,y+(1+sy)*h/2]};
}

const arity={M:2,L:2,Q:4,C:6,Z:0};
function pathGeometry(id,points,closed) {
  if(!Array.isArray(points)||points.length<2) throw new Error(`Invalid path: ${id}`);
  const commands=[],xs=[],ys=[];
  for(const p of points){
    if(!Array.isArray(p)) throw new Error(`Invalid path: ${id}`);
    const [op,...args]=typeof p[0]==='string'?p:[commands.length?'L':'M',...p];
    if(arity[op]!==args.length||!args.every(Number.isFinite)||(!commands.length&&op!=='M'))
      throw new Error(`Invalid path command in ${id}: ${op}`);
    commands.push([op,...args]);
    for(let i=0;i<args.length;i+=2){xs.push(args[i]);ys.push(args[i+1]);}
  }
  if(closed&&commands.at(-1)[0]!=='Z') commands.push(['Z']);
  // Control points may be outside the curve. Include them in the native transform.
  let x=Infinity,y=Infinity,right=-Infinity,bottom=-Infinity;
  for(let i=0;i<xs.length;i++){
    x=Math.min(x,xs[i]);y=Math.min(y,ys[i]);
    right=Math.max(right,xs[i]);bottom=Math.max(bottom,ys[i]);
  }
  return {commands,bounds:[x,y,Math.max(.01,right-x),Math.max(.01,bottom-y)]};
}
export const palette={ink:'#1B2A38',muted:'#4A5B68',blue:'#E4EEF7',blueLine:'#436D91',green:'#E2F0E9',greenLine:'#427462',orange:'#FAECD7',orangeLine:'#A36E26',purple:'#EEE7F6',purpleLine:'#785896',gray:'#F1F3F5',grayLine:'#84929C',white:'#FFFFFF'};

const sideVector={left:[-1,0],right:[1,0],top:[0,-1],bottom:[0,1]};
function route(a,b,fromSide,toSide,kind,detour=24) {
  if(kind==='straight')return [a,b];
  if(kind!=='elbow')throw new Error(`Unsupported connector kind: ${kind}`);
  if(fromSide===toSide) {
    if(!Number.isFinite(detour)||detour<=0)throw new Error('Elbow detour must be a finite positive distance');
    if(a[0]===b[0]&&a[1]===b[1])throw new Error('Zero-length connector');
    if(fromSide==='top'){const y=Math.min(a[1],b[1])-detour;return [a,[a[0],y],[b[0],y],b];}
    if(fromSide==='bottom'){const y=Math.max(a[1],b[1])+detour;return [a,[a[0],y],[b[0],y],b];}
    if(fromSide==='left'){const x=Math.min(a[0],b[0])-detour;return [a,[x,a[1]],[x,b[1]],b];}
    const x=Math.max(a[0],b[0])+detour;return [a,[x,a[1]],[x,b[1]],b];
  }
  const v=sideVector[fromSide],z=sideVector[toSide],dx=b[0]-a[0],dy=b[1]-a[1];
  if(v[0]*dx+v[1]*dy<=0||z[0]*(-dx)+z[1]*(-dy)<=0)throw new Error('Elbow requires facing sides and a monotone route, or matching sides for a U-shaped bypass. Use visible intermediate ports or native PowerPoint for complex return paths.');
  if(v[0]&&z[0])return [a,[(a[0]+b[0])/2,a[1]],[(a[0]+b[0])/2,b[1]],b];
  if(v[1]&&z[1])return [a,[a[0],(a[1]+b[1])/2],[b[0],(a[1]+b[1])/2],b];
  return [a,v[0]?[b[0],a[1]]:[a[0],b[1]],b];
}
export class Figure {
  constructor({width=672,height=360,publicationWidthMm,font='Arial',title='',notes=''}={}) {
    if(![width,height].every(v=>Number.isFinite(v)&&v>0))throw new Error('Invalid canvas');
    const pubMm=publicationWidthMm===undefined?(width*25.4/96):publicationWidthMm;
    if(!Number.isFinite(pubMm)||pubMm<=0)throw new Error(`Invalid publicationWidthMm: ${publicationWidthMm}`);
    Object.assign(this,{width,height,publicationWidthMm:pubMm,font,title,notes,objects:new Map(),edges:[],groups:[],images:[]});
  }
  /** Convert a desired printed font size (pt at publicationWidthMm) to CSS px on this canvas. */
  pt(targetPt) {
    if(!Number.isFinite(targetPt)||targetPt<=0)throw new Error(`Invalid point size: ${targetPt}`);
    const scale=(this.width*25.4)/(this.publicationWidthMm*96);
    return Math.round(((targetPt/0.75)*scale)*100)/100;
  }
  register(id,item) {
    if(typeof id!=='string'||!id||this.objects.has(id)||this.groups.some(g=>g.name===id))throw new Error(`Duplicate or invalid object name: ${id}`);
    if(!item.bounds.every(Number.isFinite)||item.bounds[2]<=0||item.bounds[3]<=0)throw new Error(`Invalid bounds: ${id}`);
    if(item.kind!=='image'){
      if(!Number.isFinite(item.strokeWidth)||item.strokeWidth<0)throw new Error(`Invalid stroke in ${id}`);
      item.fill=paint(item.fill);
      item.stroke=paint(item.stroke);
    }
    if(item.text){
      validateText(item.text.style,id);
      for(const run of item.text.runs||[])validateText(run,id);
    }
    item.name=id;
    this.objects.set(id,item);
    return item;
  }
  add(id,text,x,y,w,h,opts={}) {
    const style={typeface:opts.font||this.font,fontSize:opts.size??this.pt(10.5),color:opts.color||palette.ink,bold:opts.bold??false,italic:opts.italic??false,alignment:opts.align||'center',verticalAlignment:opts.valign||'middle',wrap:opts.wrap||'square',insets:{left:opts.pad??5,right:opts.pad??5,top:opts.padY??2,bottom:opts.padY??2}};
    let payload=null;
    if(text!==null&&text!==undefined){
      if(Array.isArray(text)){
        const runs=text.map(entry=>{
          const r=typeof entry==='string'?{text:entry}:entry;
          if(!r||r.text===undefined||r.text===null)throw new Error(`Invalid text run in ${id}`);
          return {text:String(r.text),typeface:r.font||style.typeface,fontSize:r.size??style.fontSize,color:r.color||style.color,bold:r.bold??style.bold,italic:r.italic??style.italic,subscript:!!r.subscript,superscript:!!r.superscript,breakLine:!!r.breakLine};
        });
        payload={runs,style};
      }else if(opts.subtitle!==undefined&&opts.subtitle!==null&&String(opts.subtitle)!==''){
        payload={runs:[
          {text:String(text),typeface:style.typeface,fontSize:style.fontSize,color:style.color,bold:style.bold,italic:style.italic,subscript:false,superscript:false,breakLine:true},
          {text:String(opts.subtitle),typeface:opts.subtitleFont||style.typeface,fontSize:opts.subtitleSize??this.pt(8.8),color:opts.subtitleColor||palette.muted,bold:opts.subtitleBold??false,italic:opts.subtitleItalic??false,subscript:false,superscript:false,breakLine:false},
        ],style};
      }else{
        payload={value:String(text),style};
      }
    }
    return this.register(id,{kind:'shape',bounds:[x,y,w,h],geometry:opts.geometry||'rect',fill:opts.fill||palette.white,stroke:opts.stroke??palette.ink,strokeWidth:opts.strokeWidth??1,dashed:!!opts.dashed,text:payload});
  }
  module(id,text,x,y,w,h,opts={}) {return this.add(id,text,x,y,w,h,{fill:palette.blue,stroke:palette.blueLine,strokeWidth:1.25,bold:true,size:this.pt(10.5),...opts});}
  label(id,text,x,y,w,h,opts={}) {return this.add(id,text,x,y,w,h,{geometry:'textbox',fill:'none',stroke:'none',strokeWidth:0,pad:0,size:this.pt(9.5),...opts});}
  /** Pairs are a polyline. Alternatively pass absolute SVG M/L/Q/C/Z command arrays. */
  path(id,points,{fill='none',color=palette.ink,width=1,closed=false,dashed=false}={}) {
    return this.register(id,{kind:'path',...pathGeometry(id,points,closed),closed,fill,stroke:color,strokeWidth:width,dashed});
  }
  image(id,bytes,x,y,w,h,{alt=id,crop,contentType='image/png',fit='contain'}={}) {
    if(!['contain','cover','stretch'].includes(fit))throw new Error(`Unsupported picture fit: ${fit}`);
    if(crop&&(!['left','top','right','bottom'].every(k=>Number.isFinite(crop[k])&&crop[k]>=0&&crop[k]<1)||crop.left+crop.right>=1||crop.top+crop.bottom>=1))throw new Error(`Invalid image crop: ${id}`);
    if(!['image/png','image/jpeg','image/webp'].includes(contentType))throw new Error('Use PNG, JPEG or WebP picture assets');
    const im=this.register(id,{kind:'image',bounds:[x,y,w,h],bytes:Buffer.from(bytes),alt,crop,contentType,fit});
    this.images.push({name:id,alt,bounds:[x,y,w,h],fit,...(crop?{crop}:{})});return im;
  }
  panel(id,title,x,y,w,h,{fill='none',stroke=palette.grayLine,strokeWidth=1,titleSize,titleColor,...opts}={}) {
    const tSize=titleSize??this.pt(11.5);
    const box=this.add(id,null,x,y,w,h,{fill,stroke,strokeWidth,...opts});
    this.label(`${id}.title`,title,x+8,y+5,w-16,Math.max(22,Math.ceil(tSize*1.45)),{align:'left',bold:true,size:tSize,...(titleColor?{color:titleColor}:{})});return box;
  }
  tokens(id,labels,x,y,{cell=24,gap=5,fill=palette.blue,stroke=palette.blueLine,masked=[],size=this.pt(9.5),bold=false}={}) {
    const ids=labels.map((t,i)=>{const n=`${id}.${i}`;this.add(n,t,x+i*(cell+gap),y,cell,cell,{fill:masked.includes(i)?palette.gray:fill,stroke:masked.includes(i)?palette.grayLine:stroke,size,bold,pad:0});return n;});
    this.group(id,ids);return ids;
  }
  matrix(id,rows,x,y,{cell=24,gap=2,highlight=(r,c)=>r===c,fill=palette.blue,mutedFill=palette.gray,stroke='none',strokeWidth=0,color=palette.ink,size=this.pt(9.5),bold=false}={}) {
    const ids=[];rows.forEach((row,r)=>row.forEach((t,c)=>{const n=`${id}.${r}.${c}`;this.add(n,String(t),x+c*(cell+gap),y+r*(cell+gap),cell,cell,{fill:highlight(r,c)?fill:mutedFill,stroke,strokeWidth,color,size,bold,pad:0});ids.push(n);}));this.group(id,ids);return ids;
  }
  group(id,children) {
    if(typeof id!=='string'||!id||this.objects.has(id)||this.groups.some(g=>g.name===id))
      throw new Error(`Duplicate or invalid group: ${id}`);
    const known=n=>this.objects.has(n)||this.groups.some(g=>g.name===n);
    if(children.length<2||new Set(children).size!==children.length||!children.every(known))
      throw new Error('Groups need at least two distinct existing objects or groups');
    if(this.groups.some(g=>g.children.some(n=>children.includes(n))))
      throw new Error('Overlapping groups are unsupported. Nest the child group instead.');
    this.groups.push({name:id,children:[...children]});
    return id;
  }
  connect(id,from,to,options={}) {
    const {kind='straight',detour=24,color=palette.ink,width=2.6,dashed=false,
      directed=true,arrowWidth='med',arrowLength='med',behind=false}=options;
    if(color==='none'||!Number.isFinite(width)||width<=0||typeof directed!=='boolean'||
       ![arrowWidth,arrowLength].every(v=>['sm','med','lg'].includes(v)))
      throw new Error(`Invalid connector styling: ${id}`);
    const a=this.objects.get(from),b=this.objects.get(to);
    if([a,b].some(o=>o?.kind!=='shape'||!['rect','roundRect','textbox','ellipse'].includes(o.geometry)))
      throw new Error('Connector endpoints must be existing native rectangles, text boxes or ellipses');
    const auto=kind==='straight'&&(a.geometry==='ellipse'||b.geometry==='ellipse');
    const start=port(a,b,options.fromSide??(auto?'auto':'right'));
    const end=port(b,a,options.toSide??(auto?'auto':'left'));
    const fromSide=start.side,toSide=end.side;
    if(kind==='elbow'&&(!sideVector[fromSide]||!sideVector[toSide]))
      throw new Error('Elbows use cardinal ports');
    const points=route(start.point,end.point,fromSide,toSide,kind,detour);
    if(points[0].every((v,i)=>v===points.at(-1)[i]))throw new Error('Zero-length connector');
    const sh=this.path(id,points,{color,width,dashed});
    const edge={name:id,from,to,fromSide,toSide,kind,directed,arrowWidth,arrowLength};
    Object.assign(sh,{kind:'connector',connectorKind:kind,edge,points});
    this.edges.push(edge);
    if(behind){
      const entries=[...this.objects.entries()].slice(0,-1);
      entries.splice(entries.findIndex(([n])=>n===from||n===to),0,[id,sh]);
      this.objects=new Map(entries);
    }
    return sh;
  }
  /** Generate an SVG string without loading any presentation or raster library. */
  async svg() {
    const {toSVG}=await import('./vector.mjs');
    return toSVG(this);
  }
  async export(file,{contract}={}) {
    file=path.resolve(file);
    const ext=path.extname(file);
    if(!['.svg','.pptx'].includes(ext)) throw new Error('Use a .svg or .pptx output filename');
    await fs.mkdir(path.dirname(file),{recursive:true});
    try{await fs.access(file);throw new Error(`Output exists: ${file}`);}catch(e){if(e.code!=='ENOENT')throw e;}
    const specFile=file.slice(0,-ext.length)+'.contract.json';
    if(contract?.publicationWidthMm!==undefined&&(!Number.isFinite(contract.publicationWidthMm)||Math.abs(contract.publicationWidthMm-this.publicationWidthMm)>.01))
      throw new Error('Use the same publicationWidthMm in Figure and contract');
    const spec=contract&&{publicationWidthMm:this.publicationWidthMm,...contract};
    const dir=await fs.mkdtemp(path.join(path.dirname(file),'.figure-'));
    try{
      const result=path.join(dir,'result'+ext);
      if(ext==='.svg') await fs.writeFile(result,await this.svg());
      else{
        const {powerpoint}=await import('./powerpoint.mjs');
        const raw=path.join(dir,'raw.pptx'),manifest=path.join(dir,'manifest.json');
        const adapter=await powerpoint(this,raw);
        const paths=[...this.objects.values()].filter(o=>['path','connector'].includes(o.kind));
        await fs.writeFile(manifest,JSON.stringify({slides:[{edges:this.edges,groups:this.groups,images:this.images,paths,...adapter}]}));
        const build=spawnSync(python,[path.join(here,'materialize.py'),raw,result,'--manifest',manifest],{encoding:'utf8'});
        if(build.status!==0)throw new Error(build.error?.message||build.stderr||build.stdout);
      }
      // Two formats of one figure may share the same independently authored assertions.
      if(spec) {
        try{await fs.writeFile(specFile,JSON.stringify(spec,null,2)+'\n',{flag:'wx'});}
        catch(e){
          if(e.code!=='EEXIST')throw e;
          if(!isDeepStrictEqual(JSON.parse(await fs.readFile(specFile,'utf8')),spec))
            throw new Error(`Different contract already exists: ${specFile}`);
        }
      }
      await fs.copyFile(result,file,fs.constants.COPYFILE_EXCL);
    }finally{await fs.rm(dir,{recursive:true,force:true});}
    return file;
  }
}
