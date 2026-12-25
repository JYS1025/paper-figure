/** Shared by the offline book, the CLI and authoring code. No filesystem or DOM dependencies. */
const own=(obj,key)=>typeof key==='string'&&Object.hasOwn(obj,key);
const table={palette:'palettes',font:'fonts',lines:'lines',scale:'scales'};
const normalize=s=>s.toLowerCase().replace(/[\s.&_-]+/g,'');
export function venueId(book,query){
  const entry=Object.entries(book.venues).find(([k,v])=>[k,v.name,...v.aliases].some(s=>normalize(s)===normalize(query)));
  if(!entry) throw Error('Unknown venue. Use the venues command.');
  return entry[0];
}
export function presetId(book,query){
  const id=Object.keys(book.presets).find(k=>[k,book.presets[k].venue+'-'+k].includes(query.toLowerCase()));
  if(!id)throw Error('Unknown preset. Choose a figure ID from list.');
  return id;
}
function clean(value,length){
  if(typeof value!=='string'||value.length>length||/[\u0000-\u001f]/u.test(value))throw Error('Check the length and formatting of the name or note.');
  return value.trim();
}
export function choose(book,id,overrides={},name='',note=''){
  if(book.schema!=='paper-figure.style-books.v1')throw Error('Unexpected catalog version.');
  id=presetId(book,id);
  const item=book.presets[id],v=book.venues[item.venue],options={...item.options,...overrides};
  for(const [key,val] of Object.entries(options)){
    if(!own(table,key)||!own(book[table[key]],val))throw Error('Unknown '+key+' selection. Run options to see the choices.');
  }
  const {palette,font,lines,scale}=options;
  const evidence={venue:v.name,paperCount:v.papers,figureCount:v.figures,paper:book.papers[item.paper],figure:item.figure,
    fonts:item.observedFonts,observation:item.observation,rule:item.rule,apply:item.apply,...book.rules[item.rule]};
  const colors=book.palettes[palette],pens=book.lines[lines];
  const source=uid=>{
    const ref=book.presets[uid];
    return {id:uid,figure:ref.figure,venue:book.venues[ref.venue].name,...book.papers[ref.paper]};
  };
  return {
    schema:'paper-figure.style.v1',id,name:clean(name,64)||id,note:clean(note,240),options,evidence,
    palette:{...colors,...(colors.source?{reference:source(colors.source)}:{book:palette})},
    type:{families:book.fonts[font],roles:book.scales[scale],units:'pt at final print size'},
    lines:{...pens,reference:source(pens.source)},
  };
}
function sameData(a,b){
  if(a===b)return true;
  if(!a||!b||typeof a!=='object'||typeof b!=='object'||Array.isArray(a)!==Array.isArray(b))return false;
  const keys=Object.keys(a);
  return keys.length===Object.keys(b).length&&keys.every(k=>own(b,k)&&sameData(a[k],b[k]));
}
// Rebuild from known tokens. Never interpret a file's arbitrary paints, paths, HTML or URLs.
export function restore(book,data){
  // The original type/color lab exported one unversioned combination per JSON.
  if(data&&data.schema===undefined&&own(book.comparison.palettes,data.palette)&&own(book.comparison.fonts,data.face)){
    const {palette,face}=data,ref=book.comparison;
    const expected={palette,face,widthMM:ref.widthMM,inks:ref.inks,
      fills:Object.fromEntries(Object.values(book.palettes[palette].colors).map((v,i)=>['ABC'[i],v.fill])),
      fontFamily:book.fonts[face].join(', '),roles:book.scales.standard,
      sources:{palette:ref.palettes[palette],face:ref.fonts[face]}};
    if(sameData(data,expected))return choose(book,expected.sources.palette,{palette,font:face},palette+'-'+face);
  }
  if(data?.schema!=='paper-figure.style.v1'||typeof data.id!=='string')throw Error('Select a paper-figure.style.v1 JSON file.');
  const rebuilt=choose(book,data.id,data.options,data.name,data.note);
  if(!sameData(rebuilt,data))throw Error('Saved values differ from this catalog. Keep the original JSON and check the version or edits.');
  return rebuilt;
}

// Pass a single installed typeface for dual export. The values below are copied to native objects.
export function figureStyle(f,s,face=s.type.families[0]){
  if(typeof face!=='string'||!face.trim()||face.includes(','))throw Error('Use one installed family for native text.');
  return {
    type(role='row'){
      const [pt,weight]=s.type.roles[role];
      return {font:face,size:f.pt(pt),bold:weight>=600,color:s.palette.neutral.ink};
    },
    box(family,role='module'){
      const {fill,stroke,text}=s.palette.colors[family];
      return {fill,stroke,color:text,strokeWidth:f.pt(s.lines.roles[role].pt)};
    },
    line(role='flow'){
      const {rgb,pt}=s.lines.roles[role];
      return {color:rgb,width:f.pt(pt)};
    }
  };
}

// Same four records in a different order. Geometry and values never depend on the palette.
// 252 pt wide at 88.9 mm. Families beyond the user's palette remain neutral.
export function specimen(s){
  const n=s.palette.neutral, families=Object.values(s.palette.colors);
  const rows=[['A',2],['B',5],['C',1],['D',4]],sorted=[...rows].sort((a,b)=>b[1]-a[1]);
  const ops=[];
  const label=(id,x,y,value,role,ink=n.ink)=>ops.push({id,kind:'text',x,y,value,role,ink});
  const rule=(id,x,y,x2,y2,pen)=>ops.push({id,kind:'line',x,y,x2,y2,pen});
  label('a',7,10,'a','panel');label('b',175,10,'b','panel');
  label('set',49,10,'Input','heading');label('rank',218,10,'Ranked','heading');
  rule('left',2,20,82,20,'frame');rule('right',170,20,250,20,'frame');
  rows.forEach(([key,score],i)=>{
    const c=families[i]||{fill:n.surface,stroke:n.stroke,text:n.ink};
    const y=34+i*21,y2=34+sorted.findIndex(r=>r[0]===key)*21;
    rule('link-'+key,80,y,172,y2,'flow');
    for(const [suffix,x,cy] of [['before',4,y],['after',172,y2]]){
      const id=suffix+'-'+key;
      ops.push({kind:'box',id,x,y:cy-8,w:76,h:16,color:c});
      label(id+'-id',x+15,cy,key,'key',c.text);
      label(id+'-value',x+53,cy,String(score),'cell',c.text);
    }
  });
  return ops;
}
export function previewSVG(s){
  const n=s.palette.neutral,pens=s.lines.roles;
  const elements=specimen(s).map(p=>{
    if(p.kind==='line'){
      const pen=pens[p.pen];
      return `<path id="${p.id}" d="M${p.x} ${p.y}L${p.x2} ${p.y2}" stroke="${pen.rgb}" stroke-width="${pen.pt}" fill="none"/>`;
    }
    if(p.kind==='box')return `<rect id="${p.id}" x="${p.x}" y="${p.y}" width="${p.w}" height="${p.h}" fill="${p.color.fill}" stroke="${p.color.stroke}" stroke-width="${pens.module.pt}"/>`;
    const [size,weight]=s.type.roles[p.role];
    return `<text id="${p.id}" x="${p.x}" y="${+(p.y+.34*size).toFixed(3)}" text-anchor="middle" fill="${p.ink}" font-size="${size}" font-weight="${weight}">${p.value}</text>`;
  });
  return `<svg xmlns="http://www.w3.org/2000/svg" width="88.9mm" height="38.1mm" viewBox="0 0 252 108" font-family="${s.type.families.join(', ')}" role="img" aria-label="Records ordered by decreasing score">
<title>Ranking four synthetic scores, preserving IDs</title>
<rect width="252" height="108" fill="${n.canvas}"/>
${elements.join('\n')}
</svg>\n`;
}
