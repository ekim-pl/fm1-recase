import * as T from './vendor/three.module.min.js';
import {previewControls} from './controls.js';

const angles = {front:[19,11], parts:[20,20], inside:[-17,63], top:[202,45]};
const degrees = Math.PI / 180;
const shellSeparation = 34;
const footSeparation = 39;

function readSTL(bytes) {
  const view = new DataView(bytes);
  const count = view.getUint32(80, true);
  if (!count || count*50+84 !== bytes.byteLength) throw Error('Invalid STL preview');
  const xyz = new Float32Array(count*9);
  for (let i=0; i<count; i++) {
    for (let k=0; k<9; k++) xyz[9*i+k] = view.getFloat32(96+50*i+4*k, true);
  }
  const geo = new T.BufferGeometry();
  geo.setAttribute('position', new T.BufferAttribute(xyz,3));
  geo.computeVertexNormals();
  return geo;
}

export function viewer(colors) {
  const canvas = document.querySelector('.stage canvas');
  const buttons = [...document.querySelectorAll('[data-view]')];
  let view = 'front', yaw, pitch, zoom, model, profile;
  const context = canvas.getContext('webgl2', {alpha:true, antialias:true});
  if (!context) {
    canvas.hidden = document.querySelector('.tools').hidden = document.querySelector('.colors').hidden = true;
    const fallback = document.querySelector('#fallback');
    fallback.hidden = false;
    const select = name => {
      fallback.src = '/views/'+name+'.png';
      buttons.forEach(b => b.setAttribute('aria-pressed', b.dataset.view===name));
    };
    buttons.forEach(b => b.onclick = () => select(b.dataset.view));
    select(view);
    document.querySelector('#hint').textContent = 'Default model photos · WebGL 2 unavailable';
    return {load: async()=>{}, color:()=>{},artwork:()=>{}};
  }
  const renderer = new T.WebGLRenderer({canvas,context,alpha:true,antialias:true});
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = T.VSMShadowMap;
  const scene = new T.Scene();
  const camera = new T.OrthographicCamera(-1,1,1,-1,1,1200);
  camera.up.set(0,0,1);
  const key = new T.DirectionalLight(0xfff6e8,2.1);
  key.position.set(-72,-92,305);
  key.castShadow = true;
  Object.assign(key.shadow.camera, {left:-130,right:130,top:130,bottom:-130,near:1,far:600});
  key.shadow.mapSize.set(1024,1024);
  key.shadow.radius = 6;
  key.shadow.blurSamples = 8;
  key.shadow.normalBias = 0.12;
  key.shadow.bias = -0.00015;
  const underside = new T.DirectionalLight(0xfffaf3,1.9);
  underside.position.set(-1,1,-2);
  scene.add(underside);
  const rim = new T.DirectionalLight(0xf4fcff,1.25);
  rim.position.set(1,1,0.5);
  scene.add(key, rim, new T.HemisphereLight(0xffffff,0x9caea3,1.64));
  const plane = new T.Mesh(new T.PlaneGeometry(600,600),new T.ShadowMaterial({opacity:.105}));
  plane.receiveShadow = true;
  scene.add(plane);
  const materials = {};
  for (const [part,color] of Object.entries(colors)) {
    materials[part] = new T.MeshStandardMaterial({color,roughness:.72});
  }

  const footMaterial = new T.MeshStandardMaterial({color:'#283139',roughness:.88});

  function draw() {
    if (!profile || !canvas.clientWidth) return;
    const aspect = canvas.clientWidth / canvas.clientHeight;
    const center = {
      parts: (profile.height+shellSeparation-profile.foot_h-footSeparation)/2,
      inside: 3,
      front: profile.height/2+3,
      top: (profile.height+profile.seam)/2
    }[view];
    const vertical = view==='parts' ? 158 : 139;
    const scale = Math.max(profile.width/161.5, profile.depth/96.5, 1);
    const half = scale * Math.max(vertical*1.30,215/aspect)/(2*zoom);
    Object.assign(camera,{left:-half*aspect,right:half*aspect,top:half,bottom:-half});
    const a = yaw*degrees, b = pitch*degrees;
    camera.position.set(450*Math.sin(a)*Math.cos(b), -450*Math.cos(a)*Math.cos(b), center+450*Math.sin(b));
    camera.lookAt(0,0,center);
    camera.updateProjectionMatrix();
    plane.visible = pitch>8;
    renderer.render(scene,camera);
  }

  function select(name) {
    view = name;
    [yaw,pitch] = angles[name];
    zoom = 1;
    buttons.forEach(b => b.setAttribute('aria-pressed', b.dataset.view===name));
    if (!profile) return;
    const p = profile, d = name==='parts' ? shellSeparation : 0;
    const base = model.getObjectByName('base');
    base.visible = name!=='top';
    base.position.set(0,-p.depth/2,0);
    const top = model.getObjectByName('top');
    top.visible = name!=='inside';
    top.position.set(0,p.depth/2,p.height+d);
    top.rotation.x = Math.PI;
    model.getObjectByName('controls').visible = name==='front';
    const feet = model.getObjectByName('feet');
    feet.visible = name==='front' || name==='parts';
    feet.position.z = name==='parts' ? -footSeparation : 0;
    const floor = feet.visible ? feet.position.z-p.foot_h : name==='top' ? p.seam : 0;
    plane.position.z = floor-.05;
    draw();
  }

  async function load(id, params) {
    const next = new T.Group();
    await Promise.all([...Object.keys(colors),'foot'].map(async part=>{
      const response = await fetch('/models/'+id+'/'+part+'.stl');
      if(!response.ok) throw Error('Unable to load '+part+'.stl');
      const geometry = readSTL(await response.arrayBuffer());
      if(part==='foot'){
        const feet = new T.Group();
        feet.name = 'feet';
        for(const [x,y] of params.feet){
          const mesh = new T.Mesh(geometry,footMaterial);
          mesh.position.set(x,y-params.depth/2,params.foot_seat-params.foot_tape);
          mesh.rotation.x = Math.PI;
          mesh.castShadow = mesh.receiveShadow = true;
          feet.add(mesh);
        }
        next.add(feet);
        return;
      }
      const uvResponse=await fetch('/models/'+id+'/'+part+'.uv');
      if(!uvResponse.ok)throw Error('Unable to load artwork coordinates');
      const uv=new Float32Array(await uvResponse.arrayBuffer());
      const size=geometry.attributes.position.count*2;
      if(uv.length!==size*2)throw Error('Artwork mesh mismatch');
      geometry.userData.layouts=[uv.subarray(0,size),uv.subarray(size)].map(a=>new T.BufferAttribute(a,2));
      geometry.setAttribute('uv',geometry.userData.layouts[1]);
      const mesh = new T.Mesh(geometry,materials[part]);
      mesh.name=part;
      mesh.castShadow = mesh.receiveShadow = true;
      next.add(mesh);
    }));
    next.add(previewControls(params));
    if (model) {
      const geometries = new Set(), controlMaterials = new Set();
      model.traverse(object=>{
        if (!object.isMesh) return;
        geometries.add(object.geometry);
        if (object.parent.name==='controls') controlMaterials.add(object.material);
      });
      geometries.forEach(geometry=>geometry.dispose());
      controlMaterials.forEach(material=>material.dispose());
      scene.remove(model);
    }
    scene.add(next);
    model=next;
    profile=structuredClone(params);
    select(view);
  }
  const rotate=(dx,dy)=>{
    yaw-=dx*.38;
    pitch=Math.max(-89.5, Math.min(89.5,pitch+dy*.38));
    draw();
  };
  const magnify=factor=>{zoom=Math.min(4,Math.max(.5,zoom*factor));draw();};
  let drag;
  canvas.onpointerdown=e=>{
    canvas.setPointerCapture(e.pointerId);
    drag=[e.clientX,e.clientY];
  };
  canvas.onpointermove=e=>{
    if(!drag || !canvas.hasPointerCapture(e.pointerId)) return;
    rotate(e.clientX-drag[0], e.clientY-drag[1]);
    drag=[e.clientX,e.clientY];
  };
  canvas.onlostpointercapture=()=>drag=null;
  canvas.onwheel=e=>{e.preventDefault();magnify(Math.exp(-e.deltaY*.001));};
  canvas.onkeydown=e=>{
    const change={ArrowUp:[0,12],ArrowDown:[0,-12],ArrowLeft:[-12,0],ArrowRight:[12,0]}[e.key];
    if(change){e.preventDefault();rotate(...change);}
  };
  buttons.forEach(b=>b.onclick=()=>select(b.dataset.view));
  document.querySelector('#home').onclick=()=>select(view);
  document.querySelector('#in').onclick=()=>magnify(1.2);
  document.querySelector('#out').onclick=()=>magnify(1/1.2);
  new ResizeObserver(()=>{
    renderer.setSize(canvas.clientWidth,canvas.clientHeight,false);
    draw();
  }).observe(canvas);
  function artwork(part,image,wrap){
    const material=materials[part];
    const geometry=model?.getObjectByName(part)?.geometry;
    if(geometry)geometry.setAttribute('uv',geometry.userData.layouts[Number(wrap)]);
    material.map?.dispose();
    material.map=image ? new T.CanvasTexture(image) : null;
    if(material.map) material.map.colorSpace=T.SRGBColorSpace;
    material.color.set(image ? '#ffffff' : colors[part]);
    material.needsUpdate=true;
    draw();
  }
  return {load,artwork,color:(name,value)=>{materials[name].color.set(value);draw();}};
}
