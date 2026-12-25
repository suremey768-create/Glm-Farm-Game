import { describe, expect, it } from 'vitest';
import { createBoundaryVertices, createTerrain, sculptTerrain, validateTerrain } from './terrain';
describe('terrain core', () => {
 it('creates a valid deterministic terrain with subtle natural elevation',()=>{const t=createTerrain(16),again=createTerrain(16);expect(validateTerrain(t)).toBe(true);expect(t.heights).toHaveLength(256);expect(t.heights).toEqual(again.heights);expect(Math.max(...t.heights)-Math.min(...t.heights)).toBeGreaterThan(.05);expect(Math.max(...t.heights)-Math.min(...t.heights)).toBeLessThan(1);});
 it('rejects unsupported dimensions',()=>{expect(()=>createTerrain(4)).toThrow();expect(()=>createTerrain(129)).toThrow();});
 it('raises terrain with radial falloff without mutating source',()=>{const t=createTerrain(16),r=sculptTerrain(t,8,8,3,1,'raise');expect(r.heights[136]!-t.heights[136]!).toBe(1);expect(t.heights[136]).not.toBe(r.heights[136]);expect(validateTerrain(r)).toBe(true);});
 it('clamps terrain to supported height limits',()=>{const r=sculptTerrain(createTerrain(16),8,8,3,100,'raise');expect(r.heights[136]).toBe(8);});
 it('builds four live boundary walls with two triangles per edge segment',()=>{const t=createTerrain(8);t.heights[0]=2;t.heights[7]=1;const vertices=createBoundaryVertices(t);expect(vertices.length).toBe(4*7*6*3);expect(vertices).toContain(2);expect(vertices).toContain(1);expect(vertices).toContain(-4.5);});
 it('rejects a boundary bottom that intersects the allowed terrain range',()=>{expect(()=>createBoundaryVertices(createTerrain(8),-3)).toThrow();});
});
