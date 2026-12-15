import { describe, expect, it } from 'vitest';
import { createTerrain, sculptTerrain, validateTerrain } from './terrain';
describe('terrain core', () => {
 it('creates a valid flat heightfield',()=>{const t=createTerrain(16);expect(validateTerrain(t)).toBe(true);expect(t.heights).toHaveLength(256);});
 it('rejects unsupported dimensions',()=>{expect(()=>createTerrain(4)).toThrow();expect(()=>createTerrain(129)).toThrow();});
 it('raises terrain with radial falloff without mutating source',()=>{const t=createTerrain(16),r=sculptTerrain(t,8,8,3,1,'raise');expect(r.heights[136]).toBe(1);expect(t.heights[136]).toBe(0);expect(validateTerrain(r)).toBe(true);});
 it('clamps terrain to supported height limits',()=>{const r=sculptTerrain(createTerrain(16),8,8,3,100,'raise');expect(r.heights[136]).toBe(8);});
});