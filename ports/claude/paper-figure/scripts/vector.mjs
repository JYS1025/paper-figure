/** Standalone SVG serializer. The shared helper is optional. Hand-written SVG is also inspectable. */
import {spawnSync} from 'node:child_process';
import {python} from './runtime.mjs';

const xml=v=>String(v).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const num=v=>Number(v.toFixed(5));
function rgb(v){
  if(v==='none')return v;
  if(!/^#?[0-9a-f]{6}$/i.test(v))throw new Error(`Expected six-digit RGB: ${v}`);
  return '#'+v.replace('#','');
}
function paint(o){
  const w=o.strokeWidth;
  return `fill="${rgb(o.fill)}" stroke="${w?rgb(o.stroke):'none'}" stroke-width="${num(w)}"`+
    (o.dashed?` stroke-dasharray="${num(4*w)} ${num(3*w)}"`:'');
}

function label(o){
  const {style:s,runs,value}=o.text;
  const [x,y,w,h]=o.bounds, p=s.insets;
  const anchor={left:'start',right:'end',center:'middle'}[s.alignment]||'middle';
  const ox=anchor==='start'?x+p.left:anchor==='end'?x+w-p.right:x+(w+p.left-p.right)/2;
  const lines=[[]];
  for(const r of runs||[{...s,text:value}]){
    for(const [j,text] of r.text.split('\n').entries()){
      if(j)lines.push([]);
      lines.at(-1).push({...r,text});
    }
    if(r.breakLine&&r!==runs.at(-1))lines.push([]);
  }
  const sizes=lines.map(line=>Math.max(...line.map(r=>r.fontSize),0)||s.fontSize);
  const total=sizes.reduce((sum,f)=>sum+f*1.16,0);
  let ty=s.verticalAlignment==='top'?y+p.top:s.verticalAlignment==='bottom'?
    y+h-p.bottom-total:y+(h+p.top-p.bottom-total)/2;
  const rows=lines.map((line,i)=>{
    const base=ty+.93*sizes[i];
    ty+=1.16*sizes[i];
    let shift=0;
    const content=line.map(r=>{
      const offset=r.subscript ? .22*r.fontSize : r.superscript ? -.38*r.fontSize : 0;
      const dy=offset-shift;
      shift=offset;
      const size=(r.subscript||r.superscript) ? .7*r.fontSize : r.fontSize;
      return `<tspan font-family="${xml(r.typeface)}" font-size="${num(size)}" fill="${rgb(r.color)}"`+
        (r.bold?' font-weight="bold"':'')+(r.italic?' font-style="italic"':'')+
        (dy?` dy="${num(dy)}"`:'')+(offset?' data-script="true"':'')+`>${xml(r.text)}</tspan>`;
    }).join('');
    return `<tspan data-line="${i}" x="${num(ox)}" y="${num(base)}">${content}</tspan>`;
  });
  return `<text xml:space="preserve" text-anchor="${anchor}">${rows.join('')}</text>`;
}

function picture(o){
  const [x,y,w,h]=o.bounds;
  const fit={stretch:'none',contain:'xMidYMid meet',cover:'xMidYMid slice'}[o.fit];
  const data=`data:${o.contentType};base64,${o.bytes.toString('base64')}`;
  const box=`x="${x}" y="${y}" width="${w}" height="${h}" preserveAspectRatio="${fit}"`;
  const id=`id="${xml(o.name)}" aria-label="${xml(o.alt)}"`;
  if(!o.crop)return `<image ${id} ${box} xlink:href="${data}"/>`;
  const result=spawnSync(python,['-c','from PIL import Image;import io,sys;print(*Image.open(io.BytesIO(sys.stdin.buffer.read())).size)'],{input:o.bytes});
  if(result.status!==0)throw new Error('Reading crop dimensions requires Pillow and a valid image');
  const [iw,ih]=result.stdout.toString().trim().split(' ').map(Number);
  const {left,right,top,bottom}=o.crop;
  const view=[iw*left,ih*top,iw*(1-left-right),ih*(1-top-bottom)].map(num).join(' ');
  // Clip to the crop itself as well as the viewport when letterboxing.
  return `<svg ${box} viewBox="${view}" overflow="hidden"><svg x="${iw*left}" y="${ih*top}" `+
    `width="${iw*(1-left-right)}" height="${ih*(1-top-bottom)}" overflow="hidden">`+
    `<image ${id} x="${-iw*left}" y="${-ih*top}" width="${iw}" height="${ih}" xlink:href="${data}"/></svg></svg>`;
}

function shape(o){
  const [x,y,w,h]=o.bounds;
  const box=`x="${x}" y="${y}" width="${w}" height="${h}"`;
  if(o.geometry==='textbox'&&o.fill==='none'&&(o.stroke==='none'||!o.strokeWidth)) return '';
  switch(o.geometry){
    case 'rect':case 'textbox':return `<rect ${box} ${paint(o)}/>`;
    case 'roundRect':return `<rect ${box} rx="${num(Math.min(w,h)/6)}" ${paint(o)}/>`;
    case 'ellipse':return `<ellipse cx="${x+w/2}" cy="${y+h/2}" rx="${w/2}" ry="${h/2}" ${paint(o)}/>`;
    case 'triangle':case 'diamond':{
      const vertices=o.geometry==='triangle'?[[.5,0],[1,1],[0,1]]:[[.5,0],[1,.5],[.5,1],[0,.5]];
      const pts=vertices.map(([a,b])=>[x+w*a,y+h*b].map(num).join(',')).join(' ');
      return `<polygon points="${pts}" ${paint(o)}/>`;
    }
    default:throw new Error(`No SVG preset for ${o.geometry}. Use an explicit path or author SVG directly.`);
  }
}

export function toSVG(f){
  const ids=new Set([...f.objects.keys(),...f.groups.map(g=>g.name)]);
  for(const n of ids)if(/\s|[\u0000-\u001f]/u.test(n))throw new Error(`Invalid SVG id: ${n}`);
  const defs=[],markers=new Map();
  function arrow(o){
    const {arrowLength,arrowWidth}=o.edge;
    // Match the size floor observed in LibreOffice's imported triangle line ends.
    // User-space lengths also prevent an accidental second multiplication by stroke width.
    const unit=Math.max(o.strokeWidth,96*.7/25.4);
    const key=[arrowLength,arrowWidth,o.stroke,unit].join('/');
    if(!markers.has(key)){
      let id='arrow-'+markers.size;
      while(ids.has(id))id+='_';
      const size={sm:2,med:3,lg:5};
      const w=num(unit*size[arrowLength]),h=num(unit*size[arrowWidth]);
      defs.push(`<marker id="${id}" orient="auto" markerUnits="userSpaceOnUse" markerWidth="${w}" markerHeight="${h}" refX="${w}" refY="${h/2}">`+
        `<path d="M0 0L${w} ${h/2}L0 ${h}Z" fill="${rgb(o.stroke)}" stroke="none"/></marker>`);
      markers.set(key,id);
    }
    return ` marker-end="url(#${markers.get(key)})"`;
  }
  function object(o){
    const id=`id="${xml(o.name)}"`;
    if(o.kind==='image')return picture(o);
    if(o.kind==='shape')return `<g ${id} data-shape="${o.geometry}">${shape(o)}${o.text?label(o):''}</g>`;
    const d=o.commands.map(([op,...args])=>op+args.map(num).join(' ')).join('');
    const e=o.edge;
    const meta=e?` data-from="${xml(e.from)}" data-to="${xml(e.to)}" data-from-side="${e.fromSide}" data-to-side="${e.toSide}"`+(e.directed?arrow(o):''):'';
    return `<path ${id} d="${d}" ${paint(o)}${meta}/>`;
  }
  // As in DrawingML, group sibling objects at the first member's layer.
  const layers=[...f.objects].map(([name,o])=>({name,markup:object(o)}));
  for(const {name,children} of f.groups){
    const wanted=new Set(children);
    const members=layers.filter(l=>wanted.has(l.name));
    const start=layers.indexOf(members[0]);
    for(const l of members)layers.splice(layers.indexOf(l),1);
    layers.splice(start,0,{name,markup:`<g id="${xml(name)}">\n${members.map(m=>m.markup).join('\n')}\n</g>`});
  }
  const mm=f.publicationWidthMm;
  return [`<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"`+
    ` width="${num(mm)}mm" height="${num(mm*f.height/f.width)}mm" viewBox="0 0 ${f.width} ${f.height}"`+
    ' stroke-linecap="round" stroke-linejoin="round">',
    f.title?`<title>${xml(f.title)}</title>`:'',
    f.notes?`<desc>${xml(f.notes)}</desc>`:'',
    defs.length?`<defs>\n${defs.join('\n')}\n</defs>`:'',
    ...layers.map(l=>l.markup),'</svg>\n'].filter(Boolean).join('\n');
}
