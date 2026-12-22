#!/usr/bin/env python3
"""WorldForge Level 1 farming plot generator. Blender-free, deterministic, Y-up."""
from __future__ import annotations
import argparse, json
from pathlib import Path
import numpy as np
import trimesh

FOOTPRINT = 2.4
GENERATOR_VERSION = "0.4.3"

def box_mesh(size, bevel):
    hx,hy,hz=(v/2 for v in size); b=min(bevel,hx*.4,hy*.4,hz*.4)
    pts=[]
    for sx in (-1,1):
        for sy in (-1,1):
            for sz in (-1,1): pts.append((sx*(hx-b),sy*(hy-b),sz*(hz-b)))
    for sx in (-1,1):
        for sy in (-1,1): pts.extend(((sx*hx,sy*(hy-b),0),(sx*(hx-b),sy*hy,0)))
    for sx in (-1,1):
        for sz in (-1,1): pts.extend(((sx*hx,0,sz*(hz-b)),(sx*(hx-b),0,sz*hz)))
    for sy in (-1,1):
        for sz in (-1,1): pts.extend(((0,sy*hy,sz*(hz-b)),(0,sy*(hy-b),sz*hz)))
    return trimesh.convex.convex_hull(np.asarray(pts,dtype=np.float64))

def paint(mesh,color,rng,variation=.025):
    f=rng.uniform(1-variation,1+variation,len(mesh.faces))
    rgba=np.empty((len(mesh.faces),4),dtype=np.uint8)
    for i,v in enumerate(color): rgba[:,i]=np.clip(v*f,0,255).astype(np.uint8)
    rgba[:,3]=255; mesh.visual.face_colors=rgba

def add_box(scene,name,center,size,color,rng,bevel=None):
    m=box_mesh(size,bevel if bevel is not None else min(size)*.1)
    m.apply_translation(center); paint(m,color,rng,variation=.065); scene.add_geometry(m,node_name=name,geom_name=name)

def add_brace(scene,name,start,end,color,rng):
    a,b=np.asarray(start,float),np.asarray(end,float); d=b-a; length=float(np.linalg.norm(d))
    m=box_mesh((length,.085,.095),.01)
    m.apply_transform(trimesh.geometry.align_vectors(np.array([1.,0.,0.]),d/length))
    m.apply_translation((a+b)*.5); paint(m,color,rng); scene.add_geometry(m,node_name=name,geom_name=name)

def soil_height(x,z):
    crowns=sum(.026*np.exp(-((x-c)/.30)**2) for c in (-.66,0,.66))
    furrows=.014*(np.exp(-((x+.33)/.12)**2)+np.exp(-((x-.33)/.12)**2))
    return .405+crowns-furrows+.002*np.cos(z*2)

def soil_surface(res=72):
    xs=np.linspace(-1.01,1.01,res); zs=np.linspace(-1.01,1.01,res)
    verts=[]; colors=[]; faces=[]
    for z in zs:
        for x in xs:
            verts.append((x,soil_height(float(x),float(z)),z))
            f=max(np.exp(-((x+.33)/.17)**2),np.exp(-((x-.33)/.17)**2))
            c=max(np.exp(-((x-v)/.34)**2) for v in (-.66,0,.66))
            tone=1-.06*f+.02*c
            colors.append((int(105*tone),int(61*tone),int(34*tone),255))
    for iz in range(res-1):
        for ix in range(res-1):
            a=iz*res+ix; b=a+1; c=a+res; d=c+1
            faces.extend(((a,c,b),(b,c,d)))
    m=trimesh.Trimesh(vertices=np.asarray(verts),faces=np.asarray(faces),process=False)
    m.visual.vertex_colors=np.asarray(colors,dtype=np.uint8); m.fix_normals()
    return m

def build_plot(seed=7):
    rng=np.random.default_rng(seed); scene=trimesh.Scene()
    # Distinct material palette: dark walnut, warm boards, honey-toned posts.
    dark=(112,69,39); mid=(193,138,75); light=(222,174,105)
    # Underframe skids and tall corner uprights create a new outer silhouette.
    for side,z in (("front",-.78),("back",.78)):
        add_box(scene,f"base_skid_{side}",(0,.065,z),(1.92,.11,.14),dark,rng,.018)
    for sx in (-1,1):
        for sz in (-1,1):
            x,z=sx*1.075,sz*1.075
            add_box(scene,f"corner_upright_{sx}_{sz}",(x,.285,z),(.19,.53,.19),light,rng,.025)
    # Three visible board courses replace the old single thick rail on all four sides.
    for level,y in enumerate((.135,.265,.395),start=1):
        color={1:(193,138,75),2:(215,161,91),3:(178,119,61)}[level]
        for side,z in (("front",-1.075),("back",1.075)):
            add_box(scene,f"{side}_wall_board_course_{level}",(0,y,z),(2.13,.105,.125),color,rng,.018)
        for side,x in (("left",-1.075),("right",1.075)):
            add_box(scene,f"{side}_wall_board_course_{level}",(x,y,0),(.125,.105,2.13),color,rng,.018)
    # Diagonal braces are structural supports at each corner, not decoration.
    for sx in (-1,1):
        for sz in (-1,1):
            x,z=sx*1.075,sz*1.075
            add_brace(scene,f"corner_brace_frontback_{sx}_{sz}",(sx*.77,.075,z),(sx*1.005,.285,z),dark,rng)
            add_brace(scene,f"corner_brace_sides_{sx}_{sz}",(x,.075,sz*.77),(x,.285,sz*1.005),dark,rng)
    # Soil slightly overlaps the inner board faces to eliminate perimeter seams.
    # Its top overlaps the cultivated surface by 5 mm.
    soil=box_mesh((2.04,.30,2.04),.025); soil.apply_translation((0,.26,0))
    paint(soil,(65,37,23),rng,.018); scene.add_geometry(soil,node_name="soil_volume",geom_name="soil_volume")
    scene.add_geometry(soil_surface(),node_name="cultivated_soil_ridges_and_furrows",geom_name="cultivated_soil_ridges_and_furrows")
    scene.metadata.update({
        "asset_id":"farming_plot_level_01","generator":"WorldForge Asset Factory",
        "generator_version":GENERATOR_VERSION,"level":1,"seed":int(seed),
        "coordinate_system":"Y-up","origin":"center of ground-contact footprint",
        "footprint":[FOOTPRINT,FOOTPRINT],"units":"world units",
        "visual_status":"pending_user_acceptance",
        "construction":"three_course_timber_board_walls_with_corner_uprights_braces_and_base_skids",
        "contains_crop_or_environmental_dressing":False})
    return scene

def main():
    p=argparse.ArgumentParser(description="Generate WorldForge farming plot Level 1.")
    p.add_argument("--output",type=Path,default=Path("artifacts/farming_plot_level_01_v043.glb"))
    p.add_argument("--seed",type=int,default=7); args=p.parse_args()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    scene=build_plot(args.seed); args.output.write_bytes(scene.export(file_type="glb"))
    meta={"asset_id":"farming_plot_level_01","generator_version":GENERATOR_VERSION,
          "level":1,"seed":args.seed,"format":"glb","coordinate_system":"Y-up",
          "origin":"center of ground-contact footprint","footprint":[FOOTPRINT,FOOTPRINT],
          "status":"pending_visual_acceptance",
          "construction":"three_course_timber_board_walls_with_corner_uprights_braces_and_base_skids",
          "crop_and_environmental_dressing_included":False}
    args.output.with_suffix(".json").write_text(json.dumps(meta,indent=2),encoding="utf-8")
    dims=scene.bounds[1]-scene.bounds[0]
    print(f"Exported: {args.output}")
    print(f"Geometries: {len(scene.geometry)} | Triangles: {sum(len(g.faces) for g in scene.geometry.values())}")
    print(f"Bounds: {dims.round(4).tolist()} | Seed: {args.seed}")

if __name__=="__main__": main()
