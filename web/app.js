import {paint,serialize} from './artwork.js';
import {viewer} from './viewer.js';

const $ = id=>document.getElementById(id);
const paths = {
  folder:'M2 19V5h7l3 3h10v11z M2 11h20',
  save:'M4 3h13l4 4v14H3V3z M8 3v6h8V3 M7 21v-8h10v8',
  reset:'M3 11a9 9 0 1 1 3 8 M3 4v7h7',
  download:'M12 3v12m-5-5 5 5 5-5 M4 15v5h16v-5',
  move:'M12 2v20M2 12h20M9 5l3-3 3 3M5 9l-3 3 3 3m14-6 3 3-3 3M9 19l3 3 3-3',
  info:'M12 2a10 10 0 1 1-.01 0M12 11v5m0-9v.4',
  fit:'M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6',
  cube:'M12 2 2 7v10l10 5 10-5V7zM2 7l10 5 10-5m-10 5v10'
};
function icon(name){
  return '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8"><path d="'+paths[name]+'"/></svg>';
}
document.querySelectorAll('i[data-icon]').forEach(i=>i.innerHTML=icon(i.dataset.icon));

const groups = {
  'Shell & fit': {width:'Width',depth:'Depth',height:'Body height',corner:'Corner radius',wall:'Wall thickness',face:'Face thickness',seam:'Split height',gap:'Opening clearance per side',fit:'Guide clearance per side',front_clips:'Front clips'},
  'Base & feet': {floor_t:'Inner floor height',dish:'Underside recess',foot_d:'Foot diameter',foot_h:'Exposed foot height',foot_seat:'Foot recess',foot_tape:'Foot adhesive',feet:'Foot centers'},
  'Battery': {battery_guides:'Positioning guides',battery_gap:'Side clearance',tape:'Tape thickness',battery:'Battery pack'},
  'Speaker': {speaker_mount:'Speaker mount',speaker_d:'Basket diameter',speaker_h:'Speaker height',speaker_rise:'Rim support height',grille_d:'Grille diameter',lug_pilot:'Mounting hole diameter',speaker:'Center',lug:'Ear offset'},
  'PCB & screws': {pcb_w:'PCB width',pcb_d:'PCB depth',pcb_t:'PCB thickness',pcb_y:'Center Y',pcb_z:'Bottom Z',post_d:'Top post diameter',base_post_d:'Base post diameter',pilot:'Pilot diameter',through:'Through hole diameter',head:'Head diameter',head_depth:'Head recess depth',mounts:'Screw centers'},
  'Front panel': {knob_d:'Knob opening',glass_seat:'Lens recess',screen_d:'Display window',glass:'Lens',keys:'Keyboard',oct:'Octave buttons',pads:'Function buttons',knobs:'Knob centers'},
  'Rear insert': {port_x:'Center X',port_width:'Insert width',port_top:'Top Z',insert_t:'Thickness',audio:'Audio',midi:'MIDI',usb:'USB-C',power:'Power switch',led:'LED'}
};
const colors={top:'#e7e6d9',base:'#38525a',ports:'#ed8642',foot:'#242e30'};
const names={top:'Upper shell',base:'Recessed base',ports:'Rear insert',foot:'Feet'};
const preview=viewer(colors);
let defaults, profile, rendered, working=false;
const unit=()=>$('unit').value;
const factor=()=>unit()==='mm'?1:25.4;
const display=x=>Number((x/factor()).toFixed(unit()==='mm'?4:5));

function report(message, state='ok'){
  $('status').textContent=message;
  $('status').dataset.state=state;
  $('validation').textContent=state==='error'?message:'';
  const lines=$('log').textContent.split('\n').slice(-80);
  $('log').textContent=[...lines,new Date().toLocaleTimeString('en-GB')+'  '+message].join('\n').trim();
  $('log').scrollTop=$('log').scrollHeight;
}
function busy(value){
  working=value;
  for(const id of ['apply','download','reset','load','save','unit','check','printer','format','material']) $(id).disabled=value;
  $('art').querySelectorAll('input,select,button').forEach(e=>e.disabled=value);
  $('fields').querySelectorAll('input').forEach(input=>input.disabled=value);
  $('apply').firstChild.textContent=value?'Working…':'Rebuild preview';
  if(value) $('download').firstChild.textContent='Working…';
  else format();
}
function tab(fit){
  $('showFit').setAttribute('aria-pressed',fit);
  $('showExport').setAttribute('aria-pressed',!fit);
  $('fit').hidden=!fit;
  $('export').hidden=fit;
}
function measure(){
  $('size').textContent=[profile.width,profile.depth,profile.height].map(display).join(' × ')+' '+unit();
  const free=profile.pcb_z-profile.floor_t-profile.tape-profile.battery[4];
  $('space').textContent=display(free)+' '+unit();
  $('space').style.color=free<.3?'#ac3a1c':'';
}
function dirty(){
  measure();
  const invalid=!$('fields').checkValidity();
  $('download').disabled=invalid||working||(!$('art').hidden&&!hasArt());
  if(invalid) report('Enter a number in every field.','error');
  else if(JSON.stringify(profile)!==rendered) report('Dimensions changed. Rebuild the preview or download to apply them.','busy');
  else report('Preview matches the current profile.');
}

function field(parent, label, values, key, accessible){
  const row=document.createElement('label');
  row.textContent=label;
  const input=document.createElement('input');
  input.setAttribute('aria-label',accessible||label);
  const flag=typeof values[key]==='boolean';
  if(flag){
    input.type='checkbox';
    input.checked=values[key];
  } else {
    input.type='number'; input.step='any'; input.required=true;
    input.value=display(values[key]);
  }
  input.oninput=()=>{
    if(input.validity.valid) values[key]=flag?input.checked:Number((input.valueAsNumber*factor()).toFixed(6));
    dirty();
  };
  if(!accessible) row.className='param';
  row.append(input);parent.append(row);
}
function settings(){
  const open=[...$('fields').querySelectorAll('details[open]')].map(d=>d.firstChild.textContent);
  $('fields').replaceChildren();
  $('units').textContent=unit();
  for(const [group,params] of Object.entries(groups)){
    const panel=document.createElement('details');
    panel.open=open.length?open.includes(group):group==='Shell & fit';
    const title=document.createElement('summary');title.textContent=group;panel.append(title);
    for(const [key,label] of Object.entries(params)){
      const val=profile[key];
      if(!Array.isArray(val)){field(panel,label,profile,key);continue;}
      const rows=Array.isArray(val[0])?val:[val];
      const head=document.createElement('p');head.textContent=label;head.className='param';panel.append(head);
      const columns=val.length===5 && rows.length===1 ?
        (key==='battery'?['X','Y','W','D','H']:group==='Rear insert'?['X','Z','W','H','R']:['X','Y','W','D','R']) : ['X','Y'];
      rows.forEach((v,i)=>{
        const grid=document.createElement('div');grid.className='grid';
        columns.forEach((col,j)=>field(grid, rows.length===1?col:col+(i+1),v,j,label+' '+(i+1)+' '+col));
        panel.append(grid);
      });
    }
    $('fields').append(panel);
  }
  measure();
}
const controls=[...$('art').querySelectorAll('input:not([type=file]),select:not(#artPart)')];
const readArt=()=>Object.fromEntries(controls.map(e=>[e.id,e.value]));
const designs={top:{settings:readArt()},base:{settings:{...readArt(),paper:colors.base}}};
let part='top', artFrame;
const hasArt=()=>!!designs[part].photo || (part==='top' && $('legend').value!=='none');
const dimensions=()=>rendered ? JSON.parse(rendered) : profile;
function updateArt(refreshBoth=false){
  cancelAnimationFrame(artFrame);
  const design=designs[part];
  const settings=design.settings=readArt();
  $('scaleValue').value=settings.scale+'%';
  $('legendControls').hidden=part!=='top';
  $('lettering').hidden=settings.legend==='none';
  $('legendColor').hidden=settings.mapping==='mask';
  $('mask').hidden=settings.mapping!=='mask';
  $('photoColors').hidden=!$('mask').hidden;
  $('maskColors').hidden=$('mask').hidden;
  if(refreshBoth)showPhoto();
  for(const key of refreshBoth?['top','base']:[part]){
    const item=designs[key], opt=item.settings;
    const active=item.photo || (key==='top' && opt.legend!=='none');
    item.atlas=active && !$('art').hidden ? paint(item.photo,dimensions(),opt,key) : null;
    preview.artwork(key,item.atlas,opt.coverage==='wrap');
    $('palette').children[key==='top'?0:1].hidden=!!item.atlas;
  }
  $('download').disabled=working||!$('fields').checkValidity()||(!$('art').hidden&&!hasArt());
}
function format(){
  const kind=$('format').value;
  const full=kind==='fullspectrum';
  $('art').hidden=kind!=='artwork'&&!full;
  $('filaments').hidden=!full;
  $('objHelp').hidden=full;
  updateArt(true);
  const specific=['zip','project'].includes(kind);
  $('printer').parentElement.hidden=!specific;
  const native=specific && $('printer').value!=='universal';
  $('stock').hidden=!native&&!full;
  const [title,description]={
    fullspectrum:['Download 3MF',names[part]+' · Snapmaker U1 · editable image map'],
    artwork:['Download artwork',names[part]+' · OBJ, MTL and PNG'],
    zip:['Download ZIP',native?'Printer project, universal files, CAD and profile':'3MF, STL, CAD, fit template and profile'],
    project:['Download 3MF',native?'Two plates · 0.4 mm nozzle · review before slicing':'One plate · 7 parts · no machine preset'],
    'FM1.svg':['Download SVG','Print at 100% and check the 50 mm line']
  }[kind]||['Download STL',kind==='foot.stl'?'One foot · print four copies':'Single part · coordinates in millimeters'];
  $('download').firstChild.textContent=title;
  $('contents').textContent=description;
  $('download').disabled=working||!$('fields').checkValidity()||(!$('art').hidden&&!hasArt());
}
function save(blob,filename){
  const a=document.createElement('a');
  a.href=URL.createObjectURL(blob);a.download=filename;a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),30000);
}
async function post(route,body){
  const response=await fetch('/api/'+route,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  if(!response.ok) throw Error((await response.json()).error||'Export failed');
  return response;
}
async function build(download=false){
  if(working || !profile) return;
  if(!$('fields').checkValidity()){tab(true);$('fields').reportValidity();return;}
  const check=$('check').checked;
  const payload={profile,check,format:$('format').value,printer:$('printer').value,material:$('material').value};
  busy(true);
  try{
    if(JSON.stringify(profile)!==rendered || check || !download){
      report(check?'Checking part and component clearances…':'Preparing 3D preview…','busy');
      const {key}=await (await post('model',{profile,check})).json();
      await preview.load(key,profile);
      rendered=JSON.stringify(profile);
      report(check?'Interference check passed for the modeled envelopes.':'Preview ready · 4 unique meshes, 7 printed parts.');
    }
    if(download){
      if(!$('art').hidden){
        if(!hasArt())throw Error('Choose panel graphics or an image first.');
        updateArt();
        payload.part=part;
        payload.wrap=$('coverage').value==='wrap';
        payload.artwork=serialize(designs[part].atlas);
        if(payload.format==='fullspectrum'){
          const ids=$('mapping').value==='mask'?['paper','ink']:['paper','second','third','fourth'];
          payload.colors=ids.map(id=>$(id).value);
        }
      }
      report('Preparing download…','busy');
      const result=await post('download',{...payload,check:false});
      const name=result.headers.get('Content-Disposition').match(/filename="([^"]+)"/)[1];
      save(await result.blob(), name);
      report(name+' is ready. Review the fit and support settings before printing.');
    }
  }catch(error){report(error.message,'error');}
  finally{busy(false);}
}
function validate(data,ref,key){
  if(Array.isArray(ref)){
    if(!Array.isArray(data)||data.length!==ref.length) throw Error('Invalid array for '+key);
    return data.map((item,i)=>validate(item,ref[i],key));
  }
  if(typeof ref!==typeof data || (typeof ref==='number'&&!Number.isFinite(data))) throw Error('Invalid value for '+key);
  return data;
}

function imageFeedback(message=''){
  $('imageError').textContent=message;
  if(message)report(message,'error');
}

function showPhoto(){
  const {photo,filename}=designs[part];
  const canvas=$('imagePreview');
  canvas.hidden=!photo;
  $('imageName').textContent=filename||'';
  if(!photo)return;
  const ctx=canvas.getContext('2d');
  const scale=Math.min(canvas.width/photo.width,canvas.height/photo.height);
  const w=photo.width*scale,h=photo.height*scale;
  ctx.clearRect(0,0,canvas.width,canvas.height);
  ctx.drawImage(photo,(canvas.width-w)/2,(canvas.height-h)/2,w,h);
}

async function loadPhoto(file){
  if(!file || working)return;
  imageFeedback();
  busy(true);
  try{
    if(file.size>20*1024*1024)throw Error('Choose an image up to 20 MiB.');
    // File.type may be empty or generic, especially after drag and drop.
    const bytes=new Uint8Array(await file.slice(0,12).arrayBuffer());
    const header=String.fromCharCode(...bytes);
    const type=header.startsWith('\x89PNG\r\n\x1a\n')?'image/png':
      header.startsWith('\xff\xd8\xff')?'image/jpeg':
      header.startsWith('RIFF')&&header.endsWith('WEBP')?'image/webp':null;
    if(!type)throw Error('Choose a PNG, JPEG or WebP image.');
    const next=await createImageBitmap(file.slice(0,file.size,type));
    designs[part].photo?.close();
    Object.assign(designs[part],{photo:next,filename:file.name||'Pasted image'});
    report('Artwork ready. Check the image placement and filament colors.');
  }catch(error){
    imageFeedback(error.name==='InvalidStateError'?'Cannot decode this image. Try another file.':error.message);
  }finally{busy(false);}
}

function setupPhotoInput(){
  const input=$('photo'), drop=$('imageDrop');
  input.onchange=()=>{
    const file=input.files[0];
    input.value=''; // Allow selecting the same file again after a failed decode.
    loadPhoto(file);
  };
  $('choosePhoto').onclick=()=>{
    imageFeedback();
    try{
      if(input.showPicker)input.showPicker();
      else input.click();
    }catch{
      input.click();
    }
  };
  const alternate=$('alternatePicker');
  alternate.hidden=typeof window.showOpenFilePicker!=='function'||window.top!==window;
  alternate.onclick=async()=>{
    try{
      const [handle]=await window.showOpenFilePicker({types:[{description:'Texture images',
        accept:{'image/png':['.png'],'image/jpeg':['.jpg','.jpeg'],'image/webp':['.webp']}}]});
      await loadPhoto(await handle.getFile());
    }catch(error){
      if(error.name!=='AbortError')imageFeedback('Picker blocked. Drop or paste your image here.');
    }
  };
  drop.ondragover=e=>{
    e.preventDefault();
    e.dataTransfer.dropEffect=working?'none':'copy';
    drop.classList.add('dragging');
  };
  drop.ondragleave=()=>drop.classList.remove('dragging');
  drop.ondrop=e=>{
    e.preventDefault();
    drop.classList.remove('dragging');
    loadPhoto(e.dataTransfer.files[0]);
  };
  document.addEventListener('paste',e=>{
    if(working || $('export').hidden || $('art').hidden)return;
    const file=e.clipboardData?.files[0];
    if(!file)return;
    e.preventDefault();
    loadPhoto(file);
  });
}

async function start(){
  const response=await fetch('/api/config');
  const config=await response.json();
  if(config.fullspectrum){
    $('format').add(new Option('Shell artwork · FullSpectrum U1 (.3mf)','fullspectrum'),1);
  }
  defaults=config.defaults;
  profile=structuredClone(defaults);
  for(const target of config.targets) $('printer').add(new Option(target.label+' · '+target.slicer,target.id));
  for(const material of config.materials) $('material').add(new Option(material,material));
  $('material').value='PETG';
  for(const [key,hex] of Object.entries(colors)){
    const item=document.createElement('label');item.className='swatch';
    item.innerHTML=names[key]+'<span><output>'+hex.toUpperCase()+'</output><input type="color" value="'+hex+'"></span>';
    item.querySelector('input').oninput=e=>{
      colors[key]=e.target.value;
      preview.color(key,e.target.value);
      item.querySelector('output').value=e.target.value.toUpperCase();
    };
    $('palette').append(item);
  }
  $('artPart').onchange=()=>{
    designs[part].settings=readArt();
    designs[part].material=$('material').value;
    part=$('artPart').value;
    for(const input of controls)input.value=designs[part].settings[input.id];
    $('material').value=designs[part].material||'PETG';
    imageFeedback();
    format();
    document.querySelector(part==='base'?'[data-view="under"]':'[data-view="front"]').click();
  };
  $('art').oninput=e=>{
    if(!controls.includes(e.target))return;
    cancelAnimationFrame(artFrame);
    artFrame=requestAnimationFrame(()=>updateArt());
  };
  $('saveLegend').onclick=()=>{
    paint(null,dimensions(),readArt(),'top',true).toBlob(blob=>save(blob,'FM1-panel.png'));
  };
  $('clearArt').onclick=()=>{
    designs[part].photo?.close();
    Object.assign(designs[part],{photo:null,filename:''});
    imageFeedback();
    format();
  };
  setupPhotoInput();
  $('showFit').onclick=()=>tab(true);
  $('showExport').onclick=()=>tab(false);
  $('fields').onsubmit=e=>{e.preventDefault();build();};
  $('unit').onchange=settings;
  $('apply').onclick=()=>build();
  $('download').onclick=()=>build(true);
  $('format').onchange=$('printer').onchange=format;
  $('reset').onclick=()=>{
    for(const design of Object.values(designs))design.photo?.close();
    imageFeedback();
    part='top';
    for(const input of $('art').querySelectorAll('input'))input.value=input.defaultValue;
    for(const select of $('art').querySelectorAll('select'))select.selectedIndex=0;
    designs.top={settings:readArt()};
    designs.base={settings:{...readArt(),paper:colors.base}};
    profile=structuredClone(defaults);settings();build();
  };
  $('save').onclick=()=>{
    if(!$('fields').checkValidity()){tab(true);report('Correct the empty fields before saving.','error');return;}
    save(new Blob([JSON.stringify(profile,null,2)+'\n'],{type:'application/json'}),'profile.json');
  };
  $('load').onclick=()=>$('upload').click();
  $('upload').onchange=async e=>{
    const file=e.target.files[0];e.target.value='';
    if(!file || working)return;
    try{
      if(file.size>32768) throw Error('Profiles must be smaller than 32 KiB.');
      const data=JSON.parse(await file.text());
      if(!data || Array.isArray(data) || typeof data!=='object') throw Error('Expected a JSON profile.');
      const next=structuredClone(defaults);
      for(const [key,val] of Object.entries(data)){
        if(!Object.hasOwn(defaults,key)) throw Error('Unknown parameter '+key);
        next[key]=validate(val,defaults[key],key);
      }
      profile=next;settings();await build();
    }catch(error){report(error.message,'error');}
  };
  settings();format();await build();
}
start().catch(e=>report(e.message,'error'));
