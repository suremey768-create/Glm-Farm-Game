export type TerrainProject = { version: 1; size: number; heights: number[] };
export function createTerrain(size: number): TerrainProject {
  if (!Number.isInteger(size) || size < 8 || size > 128) throw new Error('Terrain size must be an integer from 8 to 128.');
  const hash = (x: number, z: number) => { const v = Math.sin(x * 127.1 + z * 311.7 + 19.19) * 43758.5453123; return v - Math.floor(v); };
  const noise = (x: number, z: number, scale: number) => {
    const gx=x*scale,gz=z*scale,x0=Math.floor(gx),z0=Math.floor(gz),tx=gx-x0,tz=gz-z0,sx=tx*tx*(3-2*tx),sz=tz*tz*(3-2*tz);
    const a=hash(x0,z0),b=hash(x0+1,z0),c=hash(x0,z0+1),d=hash(x0+1,z0+1);
    return (a+(b-a)*sx)*(1-sz)+(c+(d-c)*sx)*sz;
  };
  const heights = Array.from({length:size*size},(_,i) => {
    const x=(i%size)/(size-1),z=Math.floor(i/size)/(size-1);
    return (noise(x,z,3.2)-.5)*.42+(noise(x,z,7.5)-.5)*.12;
  });
  return { version: 1, size, heights };
}
export function validateTerrain(project: TerrainProject): boolean {
  return project.version === 1 && Number.isInteger(project.size) && project.size >= 8 && project.size <= 128 &&
    project.heights.length === project.size * project.size && project.heights.every((h) => Number.isFinite(h) && h >= -4 && h <= 8);
}
export function sculptTerrain(project: TerrainProject, cx: number, cz: number, radius: number, strength: number, mode: 'raise'|'lower'|'smooth'): TerrainProject {
  const next = { ...project, heights: [...project.heights] }, source = project.heights;
  for (let z=Math.max(0,Math.floor(cz-radius)); z<=Math.min(project.size-1,Math.ceil(cz+radius)); z++)
    for (let x=Math.max(0,Math.floor(cx-radius)); x<=Math.min(project.size-1,Math.ceil(cx+radius)); x++) {
      const d=Math.hypot(x-cx,z-cz); if(d>radius) continue;
      const falloff=1-d/Math.max(radius,.001), i=z*project.size+x;
      if(mode==='raise') next.heights[i]=Math.min(8,source[i]!+strength*falloff);
      else if(mode==='lower') next.heights[i]=Math.max(-4,source[i]!-strength*falloff);
      else { let sum=0,count=0; for(let dz=-1;dz<=1;dz++) for(let dx=-1;dx<=1;dx++){const sx=x+dx,sz=z+dz;if(sx>=0&&sx<project.size&&sz>=0&&sz<project.size){sum+=source[sz*project.size+sx]!;count++;}}
        next.heights[i]=source[i]!+(sum/count-source[i]!)*Math.min(1,strength*falloff); }
    }
  return next;
}

/** Builds four terrain side walls from the live edge heights down to a fixed bottom. */
export function createBoundaryVertices(project: TerrainProject, bottomY = -4.5): Float32Array {
  const { size, heights } = project;
  if (!Number.isFinite(bottomY) || bottomY >= -4) throw new Error('Boundary bottom must be below the terrain minimum height.');
  const half = size / 2;
  const vertices: number[] = [];
  const addQuad = (a: [number, number, number], b: [number, number, number], c: [number, number, number], d: [number, number, number]) => {
    vertices.push(...a, ...b, ...c, ...a, ...c, ...d);
  };
  for (let i = 0; i < size - 1; i++) {
    const x0 = i - half, x1 = i + 1 - half;
    const z0 = i - half, z1 = i + 1 - half;
    const north0 = heights[i]!, north1 = heights[i + 1]!;
    const south0 = heights[(size - 1) * size + i]!, south1 = heights[(size - 1) * size + i + 1]!;
    const west0 = heights[i * size]!, west1 = heights[(i + 1) * size]!;
    const east0 = heights[i * size + size - 1]!, east1 = heights[(i + 1) * size + size - 1]!;
    addQuad([x0, north0, -half], [x1, north1, -half], [x1, bottomY, -half], [x0, bottomY, -half]);
    addQuad([x1, south1, half], [x0, south0, half], [x0, bottomY, half], [x1, bottomY, half]);
    addQuad([-half, west0, z0], [-half, west1, z1], [-half, bottomY, z1], [-half, bottomY, z0]);
    addQuad([half, east1, z1], [half, east0, z0], [half, bottomY, z0], [half, bottomY, z1]);
  }
  return new Float32Array(vertices);
}
