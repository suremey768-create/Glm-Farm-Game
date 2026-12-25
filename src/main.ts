import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
import { createBoundaryVertices, createTerrain, sculptTerrain, type TerrainProject } from './terrain';
import './style.css';
const viewport=document.querySelector<HTMLDivElement>('#viewport')!,status=document.querySelector<HTMLSpanElement>('#project-status')!;
const tool=document.querySelector<HTMLSelectElement>('#tool')!,brushSize=document.querySelector<HTMLInputElement>('#brush-size')!,brushStrength=document.querySelector<HTMLInputElement>('#brush-strength')!,sizeSelect=document.querySelector<HTMLSelectElement>('#terrain-size')!;
let project:TerrainProject=createTerrain(48),dirty=false,sculpting=false,lastStroke=0;
const scene=new THREE.Scene();scene.background=new THREE.Color('#a9b9b2');scene.fog=new THREE.Fog('#a9b9b2',52,110);
// Fixed orthographic camera on the (1, 1, 1) diagonal: true isometric projection.
const camera=new THREE.OrthographicCamera(-36,36,36,-36,.1,240);camera.position.set(40,40,40);camera.lookAt(0,0,0);
const renderer=new THREE.WebGLRenderer({antialias:true,powerPreference:'low-power'});renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));renderer.shadowMap.enabled=true;renderer.outputColorSpace=THREE.SRGBColorSpace;viewport.appendChild(renderer.domElement);
const controls=new OrbitControls(camera,renderer.domElement);controls.enableDamping=true;controls.target.set(0,0,0);controls.enableRotate=false;controls.enablePan=true;controls.screenSpacePanning=true;controls.minZoom=.7;controls.maxZoom=3.5;controls.mouseButtons.LEFT=THREE.MOUSE.PAN;controls.mouseButtons.RIGHT=THREE.MOUSE.PAN;controls.touches.ONE=THREE.TOUCH.PAN;controls.touches.TWO=THREE.TOUCH.DOLLY_PAN;
scene.add(new THREE.HemisphereLight(0xe9f0e5,0x77614a,1.8));const sun=new THREE.DirectionalLight(0xffedcf,2.1);sun.position.set(-18,35,20);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);scene.add(sun);
const floor=new THREE.Mesh(new THREE.PlaneGeometry(200,200),new THREE.MeshStandardMaterial({color:'#87917c',roughness:1}));floor.rotation.x=-Math.PI/2;floor.position.y=-4.2;floor.receiveShadow=true;scene.add(floor);

function hashNoise(x:number,y:number){const v=Math.sin(x*127.1+y*311.7+74.7)*43758.5453123;return v-Math.floor(v);}
function smoothNoise(x:number,y:number,scale:number){const gx=x*scale,gy=y*scale,x0=Math.floor(gx),y0=Math.floor(gy),tx=gx-x0,ty=gy-y0,sx=tx*tx*(3-2*tx),sy=ty*ty*(3-2*ty),a=hashNoise(x0,y0),b=hashNoise(x0+1,y0),c=hashNoise(x0,y0+1),d=hashNoise(x0+1,y0+1);return (a+(b-a)*sx)*(1-sy)+(c+(d-c)*sx)*sy;}
function createGroundTexture(){const size=1024,data=new Uint8Array(size*size*4),grass=[111,139,79],grassLight=[137,155,94],soil=[125,96,66],soilLight=[151,119,79];for(let y=0;y<size;y++)for(let x=0;x<size;x++){const u=x/size,v=y/size,broad=smoothNoise(u,v,7),detail=smoothNoise(u,v,37),mix=THREE.MathUtils.smoothstep(broad+.22*(detail-.5),.39,.59),grain=(detail-.5)*12+(hashNoise(x,y)-.5)*7,gt=grass.map((c,i)=>THREE.MathUtils.lerp(c,grassLight[i]!,detail)),st=soil.map((c,i)=>THREE.MathUtils.lerp(c,soilLight[i]!,detail)),i=(y*size+x)*4;for(let k=0;k<3;k++)data[i+k]=THREE.MathUtils.clamp(THREE.MathUtils.lerp(gt[k]!,st[k]!,mix)+grain,0,255);data[i+3]=255;}const tex=new THREE.DataTexture(data,size,size,THREE.RGBAFormat);tex.colorSpace=THREE.SRGBColorSpace;tex.wrapS=THREE.ClampToEdgeWrapping;tex.wrapT=THREE.ClampToEdgeWrapping;tex.anisotropy=renderer.capabilities.getMaxAnisotropy();tex.needsUpdate=true;return tex;}
const groundTexture=createGroundTexture();
\nconst terrainGroup=new THREE.Group();scene.add(terrainGroup);const raycaster=new THREE.Raycaster(),pointer=new THREE.Vector2();
const brush=new THREE.Mesh(new THREE.RingGeometry(.92,1,48),new THREE.MeshBasicMaterial({color:'#fff4b8',side:THREE.DoubleSide,depthTest:false}));brush.rotation.x=-Math.PI/2;brush.visible=false;brush.renderOrder=10;scene.add(brush);
function buildTerrain(){
 for(const child of terrainGroup.children){const mesh=child as THREE.Mesh;mesh.geometry.dispose();const material=mesh.material;if(Array.isArray(material))material.forEach(m=>m.dispose());else material.dispose();}
 terrainGroup.clear();
 const n=project.size,g=new THREE.PlaneGeometry(n,n,n-1,n-1);g.rotateX(-Math.PI/2);const p=g.attributes.position as THREE.BufferAttribute;
 for(let z=0;z<n;z++)for(let x=0;x<n;x++)p.setY(z*n+x,project.heights[z*n+x]!);g.computeVertexNormals();
 const m=new THREE.Mesh(g,new THREE.MeshStandardMaterial({map:groundTexture,roughness:1,color:'#f5f1e7'}));m.castShadow=true;m.receiveShadow=true;terrainGroup.add(m);
 const wallGeometry=new THREE.BufferGeometry();wallGeometry.setAttribute('position',new THREE.BufferAttribute(createBoundaryVertices(project),3));wallGeometry.computeVertexNormals();
 const walls=new THREE.Mesh(wallGeometry,new THREE.MeshStandardMaterial({color:'#806346',roughness:1,side:THREE.DoubleSide}));walls.castShadow=true;walls.receiveShadow=true;terrainGroup.add(walls);
 const bottom=new THREE.Mesh(new THREE.PlaneGeometry(n,n),new THREE.MeshStandardMaterial({color:'#806346',roughness:1,side:THREE.DoubleSide}));bottom.rotation.x=-Math.PI/2;bottom.position.y=-4.5;bottom.receiveShadow=true;terrainGroup.add(bottom);
 document.querySelector('#terrain-stats')!.textContent=n+' × '+n+' vertices';
}
function resize(){const w=viewport.clientWidth,h=viewport.clientHeight,aspect=w/h,viewHeight=Math.max(44,66/aspect);camera.left=-viewHeight*aspect/2;camera.right=viewHeight*aspect/2;camera.top=viewHeight/2;camera.bottom=-viewHeight/2;camera.updateProjectionMatrix();renderer.setSize(w,h,false);}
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
