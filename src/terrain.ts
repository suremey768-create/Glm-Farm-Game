export type TerrainProject = { version: 1; size: number; heights: number[] };
export function createTerrain(size: number): TerrainProject {
  if (!Number.isInteger(size) || size < 8 || size > 128) throw new Error('Terrain size must be an integer from 8 to 128.');
  return { version: 1, size, heights: Array(size * size).fill(0) };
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