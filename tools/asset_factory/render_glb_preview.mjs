import { chromium } from 'playwright';
import fs from 'node:fs/promises';
import path from 'node:path';

const input = process.argv[2];
const outputDir = process.argv[3] ?? 'artifacts/visual-review';
if (!input) throw new Error('Usage: node render_glb_preview.mjs <model.glb> [output-dir]');

const absoluteInput = path.resolve(input);
const relativeInput = path.relative(process.cwd(), absoluteInput).split(path.sep).join('/');
await fs.access(absoluteInput);
await fs.mkdir(outputDir, { recursive: true });

const browser = await chromium.launch({ headless: true, args: ['--no-sandbox'] });
try {
  const page = await browser.newPage({ viewport: { width: 1440, height: 1080 }, deviceScaleFactor: 1 });
  page.on('console', msg => { if (msg.type() === 'error') console.error('BROWSER:', msg.text()); });
  page.on('pageerror', error => console.error('PAGE ERROR:', error.message));
  await page.goto('http://127.0.0.1:8000/', { waitUntil: 'domcontentloaded' });
  await page.setContent(`<!doctype html>
<html><head><meta charset="utf-8"><style>
html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#d9d5cb}
#view{width:100%;height:100%}#info{position:absolute;left:18px;top:14px;padding:8px 12px;background:#fffD;border-radius:6px;font:14px Arial;color:#222}
</style></head><body><div id="view"></div><div id="info">GLB visual review</div>
<script type="module">
import * as THREE from '/node_modules/three/build/three.module.js';
import { GLTFLoader } from '/node_modules/three/examples/jsm/loaders/GLTFLoader.js';
const scene=new THREE.Scene(); scene.background=new THREE.Color(0xd9d5cb);
const camera=new THREE.PerspectiveCamera(35,1440/1080,.01,100);
const renderer=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
renderer.setSize(1440,1080); renderer.setPixelRatio(1);
renderer.outputColorSpace=THREE.SRGBColorSpace;
renderer.toneMapping=THREE.ACESFilmicToneMapping; renderer.toneMappingExposure=1.15;
document.querySelector('#view').appendChild(renderer.domElement);
scene.add(new THREE.HemisphereLight(0xffffff,0x777064,2.0));
const key=new THREE.DirectionalLight(0xffffff,3.0); key.position.set(4,7,5); scene.add(key);
const fill=new THREE.DirectionalLight(0xffffff,1.0); fill.position.set(-5,3,-4); scene.add(fill);
const grid=new THREE.GridHelper(8,16,0x99958b,0xbdb8ad); grid.position.y=-0.015; scene.add(grid);
const url='/${relativeInput}';
const gltf=await new GLTFLoader().loadAsync(url);
const model=gltf.scene; scene.add(model);
const box=new THREE.Box3().setFromObject(model); const size=box.getSize(new THREE.Vector3()); const center=box.getCenter(new THREE.Vector3());
model.position.sub(center); model.position.y-=box.min.y;
const maxDim=Math.max(size.x,size.y,size.z);
const target=new THREE.Vector3(0,size.y/2,0);
const distance=maxDim*2.8;
window.setView=(x,y,z)=>{camera.position.set(x*distance,target.y+y*distance,z*distance);camera.lookAt(target);renderer.render(scene,camera)};
window.modelInfo={width:size.x,height:size.y,depth:size.z,meshes:0,triangles:0,materials:new Set()};
model.traverse(o=>{if(o.isMesh){window.modelInfo.meshes++;const g=o.geometry;window.modelInfo.triangles+=(g.index?g.index.count:g.attributes.position.count)/3;for(const m of (Array.isArray(o.material)?o.material:[o.material]))window.modelInfo.materials.add(m.name||m.type)}});
window.modelInfo.materials=[...window.modelInfo.materials];
window.setView(1,0.9,1);
</script></body></html>`, { waitUntil: 'load' });
  await page.waitForFunction(() => window.modelInfo && window.setView, null, { timeout: 60000 });
  const info = await page.evaluate(() => window.modelInfo);
  const views = [
    ['01-isometric', 1, 0.9, 1],
    ['02-front', 0, 0.45, 1],
    ['03-top', 0.001, 2.5, 0.001],
    ['04-detail', 0.65, 0.7, 0.65],
  ];
  for (const [name, x, y, z] of views) {
    await page.evaluate(([a,b,c]) => window.setView(a,b,c), [x,y,z]);
    await page.waitForTimeout(250);
    await page.screenshot({ path: path.join(outputDir, name + '.png') });
  }
  await fs.writeFile(path.join(outputDir, 'model-info.json'), JSON.stringify(info, null, 2));
  console.log(JSON.stringify(info, null, 2));
} finally {
  await browser.close();
}
