/** Portable adapter. The same native path and text builder finishes both hosts. */
import {spawnSync} from 'node:child_process';
import {pptxgen, python} from './runtime.mjs';

const color = value => value.replace('#','').toUpperCase();
const position = ([x,y,w,h]) => ({x:x/96, y:y/96, w:w/96, h:h/96});

function webpToPng(bytes) {
  const convert = [
    'import io,sys',
    'from PIL import Image',
    'im=Image.open(io.BytesIO(sys.stdin.buffer.read()))',
    'im.save(sys.stdout.buffer,format="PNG")',
  ].join('\n');
  const res=spawnSync(python,['-c',convert],{input:bytes,maxBuffer:128*1024*1024});
  if(res.status!==0)throw new Error(`WebP conversion failed: ${res.error?.message||res.stderr.toString()}`);
  return res.stdout;
}

export async function powerpoint(figure,raw) {
  const PptxGenJS=pptxgen(),pptx=new PptxGenJS();
  pptx.defineLayout({name:'FIGURE',width:figure.width/96,height:figure.height/96});
  Object.assign(pptx,{layout:'FIGURE', title:figure.title, subject:'Editable research figure',
    author:'', company:'', lang:'en-US'});
  const slide=pptx.addSlide(), richText=[];
  slide.background={color:'FFFFFF'};
  slide.addNotes(`${figure.title}\n${figure.notes}`);
  for(const [name,o] of figure.objects){
    const options={...position(o.bounds),objectName:name};
    if(o.kind==='image'){
      const webp=o.contentType==='image/webp';
      const bytes=webp?webpToPng(o.bytes):o.bytes;
      const mime=webp?'image/png':o.contentType;
      slide.addImage({...options,data:`data:${mime};base64,${bytes.toString('base64')}`,altText:o.alt});
      continue;
    }
    const geometry=o.geometry==='textbox'?'rect':o.geometry||'rect';
    const shape=pptx.ShapeType[geometry];
    if(!shape)throw new Error(`Unsupported native shape: ${geometry}`);
    if(o.fill!=='none')options.fill={color:color(o.fill)};
    if(o.stroke!=='none'&&o.strokeWidth>0){
      options.line={color:color(o.stroke),width:o.strokeWidth*.75,...(o.dashed?{dashType:'dash'}:{})};
    }
    if(!o.text){
      slide.addShape(shape,options);
      continue;
    }
    const {runs,style:t,value}=o.text, p=t.insets||{};
    // Rich runs replace only this generated text through materialize.py.
    const plain=runs?runs.map(r=>r.text+(r.breakLine?'\n':'')).join(''):value;
    if(runs)richText.push({name,runs});
    slide.addText(plain,{
      ...options,shape,align:t.alignment||'center',
      valign:t.verticalAlignment==='middle'?'mid':t.verticalAlignment||'mid',
      // PptxGenJS margins in the supported adapter version map to lIns, rIns, bIns, tIns.
      margin:[p.left??5,p.right??5,p.bottom??2,p.top??2].map(v=>v*.75),
      wrap:t.wrap!=='none',paraSpaceAfterPt:0,charSpacing:0,
      fontFace:t.typeface||figure.font,fontSize:t.fontSize*.75,color:color(t.color),
      bold:!!t.bold,italic:!!t.italic,
    });
  }
  await pptx.writeFile({fileName:raw});
  return {richText};
}
