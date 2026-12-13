// Match surface.layout in millimeters, with a 5% bleed for unpainted faces.
function panel(ctx,p,style){
  ctx.strokeStyle=ctx.fillStyle=style.mapping==='mask'?style.ink:style.letterInk;
  ctx.lineWidth=.55;
  ctx.lineJoin='round';
  ctx.textAlign='center';
  ctx.textBaseline='middle';
  const studio=style.legend==='dial';
  const labels=['MASTER','SELECT','PRESETS','ALGORITHM','KNOB 1','KNOB 2','KNOB 3','KNOB 4'];
  const r=p.knob_d/2+p.gap+.8;
  p.knobs.forEach(([x,y],i)=>{
    ctx.beginPath();
    ctx.arc(x,-y,r,0,Math.PI*2);
    ctx.stroke();
    if(studio){
      for(let j=0;j<=10;j++){
        const a=Math.PI*(.75+j*.15);
        const outer=r+(j%5===0?1.7:1.15);
        ctx.beginPath();
        ctx.moveTo(x+(r+.45)*Math.cos(a),-y+(r+.45)*Math.sin(a));
        ctx.lineTo(x+outer*Math.cos(a),-y+outer*Math.sin(a));
        ctx.stroke();
      }
    }
    ctx.font='bold 3.1px Arial,sans-serif';
    ctx.fillText(labels[i],x,-y-r-(studio?3.5:2.6),14.5);
  });
  for(const key of ['glass','oct','pads','keys']){
    const [x,y,w,h,corner]=p[key], gap=p.gap+.8;
    ctx.beginPath();
    ctx.roundRect(x-w/2-gap,-y-h/2-gap,w+2*gap,h+2*gap,corner+gap);
    ctx.stroke();
  }
  const [x,y,w,h]=p.glass;
  const upper=y-h/2-p.gap-.8, lower=p.keys[1]+p.keys[3]/2+p.gap+.8;
  const center=-(upper+lower)/2;
  const size=Math.min(4.5,upper-lower-1.6);
  if(size<=0||!style.projectName.trim())return;
  ctx.font='900 '+size+'px Arial,sans-serif';
  if(studio){
    ctx.beginPath();
    ctx.roundRect(x-w/2,center-size*.6,w,size*1.2,1);
    ctx.fill();
    ctx.fillStyle=style.paper;
  }
  ctx.fillText(style.projectName.toUpperCase(),x,center+.1,w-3);
}

export function paint(image, profile, controls, part, transparent=false){
  const canvas=document.createElement('canvas');
  const margin=controls.coverage==='wrap'?(part==='top'?profile.height-profile.seam:profile.seam)+.25:0;
  const width=profile.width+2*margin, depth=profile.depth+2*margin;
  const resolution=1536/Math.max(width,depth);
  canvas.width=Math.max(1,Math.round(width*resolution));
  canvas.height=Math.max(1,Math.round(depth*resolution));
  const ctx=canvas.getContext('2d',{willReadFrequently:true});
  const w=canvas.width*.9, h=canvas.height*.9;
  if(image){
    const tile=controls.placement==='tile';
    const fit=controls.placement==='cover'?Math.max:Math.min;
    const scale=controls.scale/100*(tile?w/4/image.width:fit(w/image.width,h/image.height));
    ctx.save();
    ctx.translate(canvas.width/2,canvas.height/2);
    ctx.beginPath();
    ctx.rect(-w/2,-h/2,w,h);
    ctx.clip();
    ctx.translate(w*controls.shiftX/100,h*controls.shiftY/100);
    ctx.scale(scale,scale);
    ctx.translate(-image.width/2,-image.height/2);
    if(tile){
      ctx.fillStyle=ctx.createPattern(image,'repeat');
      ctx.fillRect(-2*w/scale,-2*h/scale,4*w/scale+image.width,4*h/scale+image.height);
    }else ctx.drawImage(image,0,0);
    ctx.restore();
    if(controls.mapping==='mask'){
      const frame=ctx.getImageData(0,0,canvas.width,canvas.height);
      const data=frame.data, ink=controls.ink.match(/\w\w/g).map(hex=>parseInt(hex,16));
      for(let i=0;i<data.length;i+=4){
        if(!data[i+3])continue;
        const dark=.2126*data[i]+.7152*data[i+1]+.0722*data[i+2]<controls.threshold;
        data[i+3]=dark && data[i+3]>=128 ? 255 : 0;
        if(data[i+3])data.set(ink,i);
      }
      ctx.putImageData(frame,0,0);
    }
  }
  if(part==='top' && controls.legend!=='none'){
    ctx.save();
    ctx.translate(canvas.width/2,canvas.height/2);
    ctx.scale(w/width,h/depth);
    ctx.translate(0,profile.depth/2);
    panel(ctx,profile,controls);
    ctx.restore();
  }
  if(transparent)return canvas;
  // Rasterized text and strokes have antialiased edges. Keep the two-spool
  // texture strictly binary even when a legend is composited over a photo.
  if(part==='top' && controls.legend!=='none' && controls.mapping==='mask'){
    const frame=ctx.getImageData(0,0,canvas.width,canvas.height);
    const rgb=hex=>hex.match(/\w\w/g).map(value=>parseInt(value,16));
    const ink=rgb(controls.ink), paper=rgb(controls.paper);
    const axis=ink.map((v,i)=>v-paper[i]);
    const cutoff=axis.reduce((sum,v)=>sum+v*v,0)/2;
    const data=frame.data;
    for(let i=0;i<data.length;i+=4){
      if(!data[i+3])continue;
      const score=(data[i]-paper[0])*axis[0]+(data[i+1]-paper[1])*axis[1]+(data[i+2]-paper[2])*axis[2];
      data[i+3]=score*data[i+3]>=cutoff*255?255:0;
      if(data[i+3])data.set(ink,i);
    }
    ctx.putImageData(frame,0,0);
  }
  ctx.globalCompositeOperation='destination-over';
  ctx.fillStyle=controls.paper;
  ctx.fillRect(0,0,canvas.width,canvas.height);
  return canvas;
}

export function serialize(canvas){
  const {width,height}=canvas;
  const bytes=canvas.getContext('2d').getImageData(0,0,width,height).data;
  const chunks=[];
  for(let i=0;i<bytes.length;i+=32768)
    chunks.push(String.fromCharCode(...bytes.subarray(i,i+32768)));
  return {width,height,rgba:btoa(chunks.join(''))};
}
