import * as T from './vendor/three.module.min.js';

const finishes = {
  backing: '#35383b',
  lightKey: '#e5dfcb',
  darkKey: '#2b2e31',
  button: '#3e4348',
  knob: '#222629',
  bezel: '#4e5455',
  screen: '#15242a'
};

function roundedPlate(width, depth, radius, height) {
  const x = width / 2, y = depth / 2;
  const r = Math.min(radius, x, y);
  const shape = new T.Shape();
  shape.moveTo(-x + r, -y);
  shape.lineTo(x - r, -y);
  shape.quadraticCurveTo(x, -y, x, -y + r);
  shape.lineTo(x, y - r);
  shape.quadraticCurveTo(x, y, x - r, y);
  shape.lineTo(-x + r, y);
  shape.quadraticCurveTo(-x, y, -x, y - r);
  shape.lineTo(-x, -y + r);
  shape.quadraticCurveTo(-x, -y, -x + r, -y);
  return new T.ExtrudeGeometry(shape, {depth:height, bevelEnabled:false, curveSegments:8});
}

export function previewControls(profile) {
  const group = new T.Group();
  group.name = 'controls';
  const face = profile.height;
  const materials = Object.fromEntries(Object.entries(finishes).map(([name, color]) =>
    [name, new T.MeshStandardMaterial({color, roughness:name==='screen' ? .26 : .74})]));

  function add(name, geometry, x, y, z) {
    const mesh = new T.Mesh(geometry, materials[name]);
    mesh.name = name;
    mesh.position.set(x, y-profile.depth/2, z);
    mesh.castShadow = mesh.receiveShadow = true;
    group.add(mesh);
    return mesh;
  }

  function backing(panel, name = 'backing', surface = face-.25) {
    const [x,y,width,depth,radius] = panel;
    add(name, roundedPlate(width,depth,radius,profile.face), x,y,surface-profile.face);
  }

  const [keyX,keyY,keyWidth,keyDepth] = profile.keys;
  backing(profile.keys);
  const keyPitch = keyWidth * .981 / 16;
  const key = roundedPlate(keyPitch*.816,keyDepth*.393,keyPitch*.36,1.4);
  for (let i=0; i<16; i++) {
    add('lightKey', key, keyX+(i-7.5)*keyPitch,keyY-keyDepth*.24,face-.25);
  }
  for (const i of [0,1,2,4,5,7,8,9,11,12,14]) {
    add('darkKey', key, keyX+(i-7)*keyPitch,keyY+keyDepth*.24,face-.25);
  }

  for (const [panel, columns, rows, widthRatio, depthRatio] of [
    [profile.oct,2,1,.80,.75],
    [profile.pads,6,2,.80,.75]
  ]) {
    backing(panel);
    const [x,y,width,depth] = panel;
    const dx = width/columns, dy = depth/rows;
    const button = roundedPlate(dx*widthRatio,dy*depthRatio,Math.min(dx,dy)*.08,1.4);
    for (let row=0; row<rows; row++) {
      for (let column=0; column<columns; column++) {
        add('button',button,x+(column-(columns-1)/2)*dx,y+(row-(rows-1)/2)*dy,face-.25);
      }
    }
  }

  const [screenX,screenY,glassWidth,glassDepth] = profile.glass;
  backing(profile.glass,'bezel',face-.1);
  const displaySize = Math.min(profile.screen_d,glassWidth,glassDepth)*.91;
  add('screen',roundedPlate(displaySize,displaySize,displaySize*.034,.14),screenX,screenY,face-.08);

  const knobHeight = 7;
  const knob = new T.CylinderGeometry(profile.knob_d*.49,profile.knob_d*.52,knobHeight,36);
  knob.rotateX(Math.PI/2);
  for (const [x,y] of profile.knobs) {
    add('knob',knob,x,y,face+knobHeight/2-.2);
  }

  return group;
}
