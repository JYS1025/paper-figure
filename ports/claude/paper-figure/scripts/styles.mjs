#!/usr/bin/env node
/** Load a style by figure ID or a portable project JSON. No installation required. */
import {readFileSync,writeFileSync,realpathSync,mkdirSync,existsSync} from 'node:fs';
import {join} from 'node:path';
import {pathToFileURL} from 'node:url';
import {parseArgs} from 'node:util';
import {choose,restore,venueId,previewSVG} from './style-core.mjs';
export {figureStyle} from './style-core.mjs';

const read=file=>JSON.parse(readFileSync(file,'utf8'));
const book=read(new URL('../assets/style-books.json',import.meta.url));
// @names are relative to the caller's manuscript, never the installed skill folder.
function localName(input){
  if(!input.startsWith('@'))return input;
  const name=input.slice(1);
  if(!/^[\p{L}\p{N}][\p{L}\p{N}\p{M} _-]{0,63}$/u.test(name)||name!==name.trim())
    throw Error('Use @ followed by a project name with letters, numbers, spaces, underscores or hyphens.');
  return join('figure-styles',name+'.json');
}
export function loadStyle(input,opts={}){
  input=localName(input);
  const saved=/\.json$/i.test(input)?restore(book,read(input)):choose(book,input);
  const {name=saved.name,note=saved.note,...overrides}=opts;
  return choose(book,saved.id,{...saved.options,...overrides},name,note);
}

const usage=`node scripts/styles.mjs venues | options
node scripts/styles.mjs list [VENUE] [--rule ID]
node scripts/styles.mjs show ID_OR_JSON_OR_@NAME
node scripts/styles.mjs save ID_OR_JSON_OR_@NAME FILE.json|@NAME [--name NAME] [--note TEXT]
node scripts/styles.mjs preview ID_OR_JSON FILE.svg
Use --palette ID, --font ID, --lines ID or --scale ID with show, save or preview.`;

function main(argv){
  const [command,...args]=argv;
  if(!command||command==='--help'){console.log(usage);return}
  if(command==='venues'&&!args.length){
    for(const [id,v] of Object.entries(book.venues))console.log(id,v.name,v.papers+'편',v.figures+'개');
    return;
  }
  if(command==='options'&&!args.length){
    for(const k of ['palettes','fonts','lines','scales','rules'])console.log(k,Object.keys(book[k]).join(' '));
    return;
  }
  if(command==='list'){
    const {values,positionals}=parseArgs({args,allowPositionals:true,options:{rule:{type:'string'}}});
    if(positionals.length>1)throw Error(usage);
    const venue=positionals.length?venueId(book,positionals[0]):null;
    if(venue){
      const v=book.venues[venue];
      console.log(v.name,v.papers+'편',v.figures+'개',v.papers===1?'· 한 논문 안의 사례':'',v.focus);
    }
    const found=Object.entries(book.presets).filter(([,p])=>(!venue||p.venue===venue)&&(!values.rule||p.rule===values.rule));
    if(!found.length)throw Error('No matching cases. Choose another design rule or venue.');
    for(const [id,p] of found){
      console.log([id,book.venues[p.venue].name,p.rule,p.title,...Object.values(p.options)].join('\t'));
    }
    return;
  }
  const keys=['name','note','palette','font','lines','scale'];
  const {values,positionals}=parseArgs({args,allowPositionals:true,options:Object.fromEntries(keys.map(k=>[k,{type:'string'}]))});
  const [id,out]=positionals;
  if(!['save','show','preview'].includes(command)||positionals.length!==(command==='show'?1:2))throw Error(usage);
  if(command==='save'&&out.startsWith('@')&&!values.name)values.name=out.slice(1);
  const style=loadStyle(id,values),json=JSON.stringify(style,null,2)+'\n';
  if(command==='show'){process.stdout.write(json);return}
  const svg=command==='preview';
  const file=svg?out:localName(out);
  if(!file.toLowerCase().endsWith(svg?'.svg':'.json'))throw Error(usage);
  if(!svg&&out.startsWith('@'))mkdirSync('figure-styles',{recursive:true});
  writeFileSync(file,svg?previewSVG(style):json,{flag:'wx'});
  console.log(style.name,'→',file);
}

if(process.argv[1]&&existsSync(process.argv[1])&&import.meta.url===pathToFileURL(realpathSync(process.argv[1])).href){
  try{main(process.argv.slice(2))}catch(e){console.error(e.message);process.exitCode=1}
}
