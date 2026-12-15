import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
import { createBoundaryVertices, createTerrain, sculptTerrain, type TerrainProject } from './terrain';
import './style.css';
const viewport=document.querySelector<HTMLDivElement>('#viewport')!,status=document.querySelector<HTMLSpanElement>('#project-status')!;
const tool=document.querySelector<HTMLSelectElement>('#tool')!,brushSize=document.querySelector<HTMLInputElement>('#brush-size')!,brushStrength=document.querySelector<HTMLInputElement>('#brush-strength')!,sizeSelect=document.querySelector<HTMLSelectElement>('#terrain-size')!;
let project:TerrainProject=createTerrain(48),dirty=false,sculpting=false,lastStroke=0;
const scene=new THREE.Scene();scene.background=new THREE.Color('#9bb5c2');scene.fog=new THREE.Fog('#9bb5c2',45,100);
const camera=new THREE.PerspectiveCamera(42,1,.1,200);camera.position.set(34,31,38);
const renderer=new THREE.WebGLRenderer({antialias:true,powerPreference:'low-power'});renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));renderer.shadowMap.enabled=true;renderer.outputColorSpace=THREE.SRGBColorSpace;viewport.appendChild(renderer.domElement);
const controls=new OrbitControls(camera,renderer.domElement);controls.enableDamping=true;controls.target.set(0,0,0);controls.maxPolarAngle=Math.PI*.48;controls.minDistance=12;controls.maxDistance=85;controls.mouseButtons.LEFT=THREE.MOUSE.ROTATE;controls.mouseButtons.RIGHT=THREE.MOUSE.PAN;controls.touches.ONE=THREE.TOUCH.ROTATE;controls.touches.TWO=THREE.TOUCH.DOLLY_PAN;
scene.add(new THREE.HemisphereLight(0xe4f2ff,0x78634c,2));const sun=new THREE.DirectionalLight(0xfff1d6,2.4);sun.position.set(-18,35,20);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);scene.add(sun);
const floor=new THREE.Mesh(new THREE.PlaneGeometry(200,200),new THREE.MeshStandardMaterial({color:'#718a63',roughness:1}));floor.rotation.x=-Math.PI/2;floor.position.y=-4.2;floor.receiveShadow=true;scene.add(floor);
const terrainGroup=new THREE.Group();scene.add(terrainGroup);const raycaster=new THREE.Raycaster(),pointer=new THREE.Vector2();
const brush=new THREE.Mesh(new THREE.RingGeometry(.92,1,48),new THREE.MeshBasicMaterial({color:'#fff4b8',side:THREE.DoubleSide,depthTest:false}));brush.rotation.x=-Math.PI/2;brush.visible=false;brush.renderOrder=10;scene.add(brush);
function buildTerrain(){
 for(const child of terrainGroup.children){const mesh=child as THREE.Mesh;mesh.geometry.dispose();const material=mesh.material;if(Array.isArray(material))material.forEach(m=>m.dispose());else material.dispose();}
 terrainGroup.clear();
 const n=project.size,g=new THREE.PlaneGeometry(n,n,n-1,n-1);g.rotateX(-Math.PI/2);const p=g.attributes.position as THREE.BufferAttribute;
 for(let z=0;z<n;z++)for(let x=0;x<n;x++)p.setY(z*n+x,project.heights[z*n+x]!);g.computeVertexNormals();
 const m=new THREE.Mesh(g,new THREE.MeshStandardMaterial({color:'#78a85d',roughness:.96}));m.castShadow=true;m.receiveShadow=true;terrainGroup.add(m);
 const wallGeometry=new THREE.BufferGeometry();wallGeometry.setAttribute('position',new THREE.BufferAttribute(createBoundaryVertices(project),3));wallGeometry.computeVertexNormals();
 const walls=new THREE.Mesh(wallGeometry,new THREE.MeshStandardMaterial({color:'#76513a',roughness:1,side:THREE.DoubleSide}));walls.castShadow=true;walls.receiveShadow=true;terrainGroup.add(walls);
 const bottom=new THREE.Mesh(new THREE.PlaneGeometry(n,n),new THREE.MeshStandardMaterial({color:'#76513a',roughness:1,side:THREE.DoubleSide}));bottom.rotation.x=-Math.PI/2;bottom.position.y=-4.5;bottom.receiveShadow=true;terrainGroup.add(bottom);
 document.querySelector('#terrain-stats')!.textContent=n+' × '+n+' vertices';
}
function resize(){const w=viewport.clientWidth,h=viewport.clientHeight;camera.aspect=w/h;camera.updateProjectionMatrix();renderer.setSize(w,h,false);}
new ResizeObserver(resize).observe(viewport);resize();buildTerrain();
function markDirty(){dirty=true;status.textContent='Unsaved changes';}
function hitTerrain(e:PointerEvent){const r=renderer.domElement.getBoundingClientRect();pointer.set((e.clientX-r.left)/r.width*2-1,-((e.clientY-r.top)/r.height)*2+1);raycaster.setFromCamera(pointer,camera);const hit=raycaster.intersectObject(terrainGroup.children[0]!,false)[0];return hit?.point?{x:hit.point.x+project.size/2,z:hit.point.z+project.size/2,y:hit.point.y}:null;}
function onPointerMove(e:PointerEvent){const hit=hitTerrain(e);if(!hit){brush.visible=false;return;}brush.visible=true;const radius=Number(brushSize.value);brush.scale.setScalar(radius);brush.position.set(hit.x-project.size/2,hit.y+.06,hit.z-project.size/2);
 if(!sculpting||performance.now()-lastStroke<24)return;lastStroke=performance.now();project=sculptTerrain(project,hit.x,hit.z,radius,Number(brushStrength.value)/100,tool.value as 'raise'|'lower'|'smooth');buildTerrain();markDirty();}
renderer.domElement.addEventListener('pointerdown',e=>{if(e.button!==0)return;sculpting=true;controls.enabled=false;onPointerMove(e);});
renderer.domElement.addEventListener('pointermove',onPointerMove);window.addEventListener('pointerup',()=>{sculpting=false;controls.enabled=true;});
renderer.domElement.addEventListener('pointerleave',()=>{if(!sculpting)brush.visible=false;});
brushSize.addEventListener('input',()=>document.querySelector('#brush-size-value')!.textContent=brushSize.value);
brushStrength.addEventListener('input',()=>document.querySelector('#brush-strength-value')!.textContent=(Number(brushStrength.value)/100).toFixed(2));
function reset(){project=createTerrain(Number(sizeSelect.value));buildTerrain();markDirty();}
sizeSelect.addEventListener('change',reset);document.querySelector('#reset-terrain')!.addEventListener('click',reset);
function download(blob:Blob,name:string){const url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=name;a.click();URL.revokeObjectURL(url);}
document.querySelector('#save-project')!.addEventListener('click',()=>{download(new Blob([JSON.stringify(project,null,2)],{type:'application/json'}),'glm-farm-terrain.json');dirty=false;status.textContent='Project exported';});
document.querySelector('#export-glb')!.addEventListener('click',()=>{const out=new THREE.Scene();out.add(terrainGroup.clone(true));new GLTFExporter().parse(out,result=>{download(new Blob([result as ArrayBuffer],{type:'model/gltf-binary'}),'glm-farm-terrain.glb');status.textContent='GLB exported';},error=>{console.error(error);status.textContent='Export failed';},{binary:true});});
window.addEventListener('beforeunload',e=>{if(dirty){e.preventDefault();e.returnValue='';}});
function animate(){requestAnimationFrame(animate);controls.update();renderer.render(scene,camera);}animate();
