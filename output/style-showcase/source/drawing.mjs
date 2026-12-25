/** All figures use the distributed paper-figure engines, with no imported artwork. */
import {resolve,join} from 'node:path';
import {pathToFileURL,fileURLToPath} from 'node:url';
import {writeFile,mkdir} from 'node:fs/promises';
const root=process.env.PAPER_FIGURE_DIR || fileURLToPath(new URL('../../../skills/paper-figure/',import.meta.url));
const {Figure}=await import(pathToFileURL(resolve(root,'scripts/figure.mjs')));
const {loadStyle}=await import(pathToFileURL(resolve(root,'scripts/styles.mjs')));
export const [dir,format='both']=process.argv.slice(2);
if(!dir||!['svg','both','pptx'].includes(format))throw Error('Supply a fresh output folder and optional svg, pptx or both');
export const W='#FFFFFF',pi=Math.PI,deg=pi/180,range=n=>Array.from({length:n},(_,i)=>i);
export function mix(a,b,t){
  return '#'+[1,3,5].map(i=>Math.round((1-t)*parseInt(a.slice(i,i+2),16)+t*parseInt(b.slice(i,i+2),16)).toString(16).padStart(2,'0')).join('').toUpperCase();
}
export const arc=(cx,cy,rx,ry,a,b,n)=>range(n+1).map(i=>[cx+rx*Math.cos(a+(b-a)*i/n),cy+ry*Math.sin(a+(b-a)*i/n)]);
export function canvas(id,config,ref,options){
  const style=loadStyle(ref,options),anc=style.palette.neutral;
  const f=new Figure({...config,font:config.font||style.type.families[0]});
  let seq=0,stem=id,stack=[];
  const name=key=>key||stem+'-'+(++seq);
  function push(obj){if(stack.length)stack.at(-1).push(obj.name);return obj.name}
  function group(key,fn){
    const previous=stem;stem=key;stack.push([]);fn();
    const children=stack.pop();stem=previous;
    if(children.length<2)throw Error('Expected a group at '+key);
    return push({name:f.group(key,children)});
  }
  function rect(x,y,w,h,fill='none',stroke='none',sw=0,key){
    return push(f.add(name(key),null,x,y,w,h,{fill,stroke,strokeWidth:sw}));
  }
  function circle(x,y,r,fill='none',stroke='none',sw=0,key,ry=r){
    return push(f.add(name(key),null,x-r,y-ry,2*r,2*ry,{geometry:'ellipse',fill,stroke,strokeWidth:sw}));
  }
  function path(points,fill='none',color='none',width=0,closed=false,key,dashed=false){
    return push(f.path(name(key),points,{fill,color,width,closed,dashed}));
  }
  const poly=(pts,fill,color='none',width=0,key)=>path(pts,fill,color,width,true,key);
  const line=(pts,color=anc.ink,width=1,key,dashed=false)=>path(pts,'none',color,width,false,key,dashed);
  function text(key,value,x,y,width,pt=8.5,options={}){
    const h=options.height||f.pt(pt)*1.43;
    const left=x-(options.align==='left'?0:options.align==='right'?width:width/2);
    return push(f.label(name(key),value,left,y-h/2,width,h,{color:anc.ink,size:f.pt(pt),wrap:'none',padY:0,pad:0,...options}));
  }
  function tip(end,theta,length,color,width=.78,key){
    const [x,y]=end,c=Math.cos(theta),s=Math.sin(theta);
    poly([[x,y],...[1,-1].map(sign=>[x-length*c+sign*.5*width*length*s,y-length*s-sign*.5*width*length*c])],color,'none',0,key);
  }
  function arrow(points,color,width=1.5,length=8,key,dashed=false){
    const [x,y]=points.at(-1),[u,v]=points.at(-2),theta=Math.atan2(y-v,x-u);
    line([...points.slice(0,-1),[x-.72*length*Math.cos(theta),y-.72*length*Math.sin(theta)]],color,width,key,dashed);
    tip([x,y],theta,length,color);
  }
  async function save(contract,raw){
    await mkdir(dir,{recursive:true});
    const basename=join(dir,id);
    for(const ext of format==='both'?['svg','pptx']:[format])await f.export(basename+'.'+ext,{contract:{publicationWidthMm:config.publicationWidthMm,minBodyPt:7.5,minScriptPt:5.5,...contract}});
    for(const [kind,what] of [['style',style],['data',raw]])await writeFile(basename+'.'+kind+'.json',JSON.stringify(what,null,2)+'\n',{flag:'wx'});
    console.log(id,f.objects.size,'native objects',f.groups.length,'groups');
  }
  return {f,style,ink:anc.ink,colors:style.palette.colors,group,rect,circle,path,poly,line,text,tip,arrow,save};
}
