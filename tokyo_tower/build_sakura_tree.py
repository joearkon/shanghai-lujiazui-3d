import os, math, random
import bpy, bmesh
from mathutils import Vector, Euler

OUT_SAKURA = r"D:\AI\gemini\shanghai_lujiazui_3towers\web_viewer\sakura_tree_hero.glb"
OUT_GREEN  = r"D:\AI\gemini\shanghai_lujiazui_3towers\web_viewer\green_tree_hero.glb"

def make_mat(name, color, rough=0.85):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = rough
    return m

def add_curved_branch(bm, uv_layer, pts, radii, segs=8, gnarl_amp=0.07):
    rings = []
    v_acc = 0.0
    for i, (p, r) in enumerate(zip(pts, radii)):
        p = Vector(p)
        if i == 0:
            tangent = (Vector(pts[1]) - p).normalized()
        elif i == len(pts) - 1:
            tangent = (p - Vector(pts[i - 1])).normalized()
        else:
            tangent = (Vector(pts[i + 1]) - Vector(pts[i - 1])).normalized()
        if i > 0:
            v_acc += (p - Vector(pts[i - 1])).length
        up_ref = Vector((0, 0, 1)) if abs(tangent.z) < 0.92 else Vector((1, 0, 0))
        side = tangent.cross(up_ref).normalized()
        bitan = side.cross(tangent).normalized()
        ring = []
        for s in range(segs):
            ang = (s / segs) * math.tau
            offset = (side * math.cos(ang) + bitan * math.sin(ang)) * r
            gnarl = 1.0 + gnarl_amp * math.sin(ang * 3.0 + i * 1.35) + (gnarl_amp * 0.5) * math.cos(ang * 5.0 - i * 0.9)
            ring.append(bm.verts.new(p + offset * gnarl))
        rings.append((ring, v_acc))

    for i in range(len(rings) - 1):
        r0, v0 = rings[i]
        r1, v1 = rings[i + 1]
        for s in range(segs):
            sn = (s + 1) % segs
            try:
                f = bm.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
                f.smooth = True
                u0, u1 = s / segs, (s + 1) / segs
                for loop, uv in zip(f.loops, [(u0, v0 * 0.45), (u1, v0 * 0.45), (u1, v1 * 0.45), (u0, v1 * 0.45)]):
                    loop[uv_layer].uv = uv
            except ValueError:
                pass
    try:
        cap = bm.faces.new(rings[-1][0])
        cap.smooth = True
    except ValueError:
        pass

def add_curved_foliage_card(bm, uv_l, col_l, center, size, rot_euler, crown_center, is_sakura=True):
    rot_m = rot_euler.to_matrix().to_4x4()
    grid_v = []
    for iy in range(3):
        row = []
        vy = (iy / 2.0) - 0.5
        for ix in range(3):
            vx = (ix / 2.0) - 0.5
            vz = (0.18 - 0.55 * (vx * vx + vy * vy)) * size
            wp = center + (rot_m @ Vector((vx * size, vy * size, vz)))
            row.append((bm.verts.new(wp), ix / 2.0, iy / 2.0, wp))
        grid_v.append(row)

    for iy in range(2):
        for ix in range(2):
            v00, u00, t00, p00 = grid_v[iy][ix]
            v10, u10, t10, p10 = grid_v[iy][ix + 1]
            v11, u11, t11, p11 = grid_v[iy + 1][ix + 1]
            v01, u01, t01, p01 = grid_v[iy + 1][ix]
            try:
                f = bm.faces.new((v00, v10, v11, v01))
                f.smooth = True
                for loop, (u, t, wp) in zip(f.loops, [(u00, t00, p00), (u10, t10, p10), (u11, t11, p11), (u01, t01, p01)]):
                    loop[uv_l].uv = (u, t)
                    rel = wp - crown_center
                    rad_f = min(1.0, rel.length / 5.2)
                    h_f = max(0.0, min(1.0, (wp.z - 2.8) / 5.6))
                    ao = 0.58 + 0.24 * rad_f + 0.24 * h_f
                    if is_sakura:
                        loop[col_l] = (min(1.0, ao * 1.04), min(1.0, ao * (0.87 + 0.13 * h_f)), min(1.0, ao * (0.94 + 0.06 * h_f)), 1.0)
                    else:
                        loop[col_l] = (min(1.0, ao * 0.94), min(1.0, ao * 1.04), min(1.0, ao * 0.92), 1.0)
            except ValueError:
                pass

def apply_spherical_normals(mesh, crown_center):
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    nrms = []
    for poly in mesh.polygons:
        for li in poly.loop_indices:
            co = mesh.vertices[mesh.loops[li].vertex_index].co
            n = co - crown_center
            n.z *= 1.38
            nrms.append(tuple(n.normalized() if n.length > 1e-4 else Vector((0, 0, 1))))
    mesh.normals_split_custom_set(nrms)

def build_botanical_tree(out_glb, is_sakura=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat_bark = make_mat("Tree_Bark", (0.24, 0.16, 0.13), rough=0.90)
    mat_leaf = make_mat("Tree_Foliage", (1.0, 0.94, 0.97) if is_sakura else (0.92, 1.0, 0.90), rough=0.72)

    bm_t = bmesh.new()
    uv_t = bm_t.loops.layers.uv.new("UVMap")
    rng = random.Random(42 if is_sakura else 99)

    # 1. Museum-Grade 12-Seg Gnarled Trunk + 5 Flared Roots
    if is_sakura:
        t_pts = [(0.0, 0.0, -0.15), (0.05, 0.03, 0.52), (0.18, 0.10, 1.38), (0.28, 0.14, 2.25), (0.20, 0.08, 3.15)]
        t_rad = [0.60, 0.38, 0.32, 0.28, 0.23]
        crown_center = Vector((0.0, 0.0, 5.5))
    else:
        t_pts = [(0.0, 0.0, -0.15), (0.02, 0.01, 0.65), (0.07, -0.04, 1.75), (0.04, 0.02, 2.90), (0.0, 0.0, 3.95)]
        t_rad = [0.54, 0.35, 0.30, 0.26, 0.21]
        crown_center = Vector((0.0, 0.0, 6.4))

    add_curved_branch(bm_t, uv_t, t_pts, t_rad, segs=12, gnarl_amp=0.085 if is_sakura else 0.06)

    for ri in range(5):
        ra = ri * (math.tau / 5) + 0.28
        r_pts = [
            (math.cos(ra) * 0.16, math.sin(ra) * 0.16, 0.78),
            (math.cos(ra) * 0.50, math.sin(ra) * 0.50, 0.22),
            (math.cos(ra) * 0.92, math.sin(ra) * 0.92, -0.08),
        ]
        add_curved_branch(bm_t, uv_t, r_pts, [0.22, 0.13, 0.05], segs=7)

    # 2. 6 Sweeping Primary Limbs + 18 Secondary Branches + 36 Fine Tertiary Twigs!
    anchors = []
    if is_sakura:
        primaries = [
            ( 12, 4.7, 6.2, 5.1, 2.6), ( 72, 4.9, 6.7, 5.4, 2.8), (132, 4.5, 6.0, 4.9, 2.5),
            (194, 4.8, 6.5, 5.3, 2.7), (254, 4.6, 6.3, 5.0, 2.6), (314, 4.4, 7.0, 6.0, 2.9),
        ]
    else:
        primaries = [
            ( 18, 3.8, 7.2, 6.7, 3.3), ( 82, 4.0, 7.8, 7.2, 3.5), (146, 3.7, 7.1, 6.6, 3.2),
            (212, 3.9, 7.6, 7.0, 3.4), (278, 3.8, 7.3, 6.8, 3.3), (336, 3.5, 8.2, 7.8, 3.6),
        ]

    for az_deg, reach, peak_z, end_z, sz in primaries:
        a = math.radians(az_deg)
        ca, sa = math.cos(a), math.sin(a)
        p0 = Vector((t_pts[-1][0], t_pts[-1][1], sz))
        p1 = Vector((ca * reach * 0.34, sa * reach * 0.34, sz + (peak_z - sz) * 0.54))
        p2 = Vector((ca * reach * 0.70, sa * reach * 0.70, peak_z))
        p3 = Vector((ca * reach * 1.00, sa * reach * 1.00, end_z))
        add_curved_branch(bm_t, uv_t, [p0, p1, p2, p3], [0.17, 0.13, 0.085, 0.04], segs=7)
        anchors.append((p2.copy(), 1.32))
        anchors.append((p3.copy(), 1.18))

        for ti, side_ang in enumerate((-0.58, 0.06, 0.60)):
            ta = a + side_ang
            t0 = p1.lerp(p2, 0.34 + ti * 0.26)
            tlen = (1.95 if is_sakura else 1.65) + rng.uniform(0.0, 0.75)
            t1 = t0 + Vector((math.cos(ta) * tlen * 0.55, math.sin(ta) * tlen * 0.55, 0.58 + (ti % 2) * 0.32))
            t2 = t0 + Vector((math.cos(ta) * tlen, math.sin(ta) * tlen, (0.10 if is_sakura else 0.45) + (ti % 2) * 0.38))
            add_curved_branch(bm_t, uv_t, [t0, t1, t2], [0.072, 0.044, 0.020], segs=5)
            anchors.append((t1.copy(), 1.16))
            anchors.append((t2.copy(), 1.05))

            # Fine dark tertiary twigs reaching outward into individual flower/leaf sprigs!
            for tw_s in (-0.48, 0.48):
                twa = ta + tw_s
                tw0 = t1.lerp(t2, 0.45)
                tw1 = tw0 + Vector((math.cos(twa) * 0.95, math.sin(twa) * 0.95, rng.uniform(-0.15, 0.42)))
                add_curved_branch(bm_t, uv_t, [tw0, tw1], [0.026, 0.011], segs=4, gnarl_amp=0.02)
                anchors.append((tw1.copy(), 0.88))

    # Central sunlit upper leader branches
    lz0 = t_pts[-1][2]
    lead = [Vector(t_pts[-1]), Vector((0.06, 0.12, lz0 + 1.8)), Vector((-0.10, 0.18, lz0 + 3.5)), Vector((-0.04, 0.08, lz0 + 4.9))]
    add_curved_branch(bm_t, uv_t, lead, [0.16, 0.12, 0.075, 0.03], segs=6)
    for ox, oy, oz, sc in ((0, 0.1, lz0+4.6, 1.38), (-1.1, 0.9, lz0+4.0, 1.24), (1.1, -0.8, lz0+4.1, 1.24), (0.9, 1.1, lz0+3.8, 1.20), (-1.1, -0.9, lz0+3.7, 1.20)):
        anchors.append((Vector((ox, oy, oz)), sc))

    mesh_t = bpy.data.meshes.new("Sakura_Trunk" if is_sakura else "Green_Trunk")
    bm_t.to_mesh(mesh_t); bm_t.free()
    obj_t = bpy.data.objects.new(mesh_t.name, mesh_t)
    obj_t.data.materials.append(mat_bark)
    bpy.context.collection.objects.link(obj_t)

    # 3. Layered Multi-Scale Curved Botanical Cards (~215 sakura / ~180 green) with AAA Spherical Normals!
    bm_l = bmesh.new()
    uv_l = bm_l.loops.layers.uv.new("UVMap")
    col_l = bm_l.loops.layers.color.new("Color")

    for anchor, asc in anchors:
        n_cards = 3 if asc >= 1.10 else 2
        for ci in range(n_cards):
            jitter = Vector((rng.uniform(-0.68, 0.68), rng.uniform(-0.68, 0.68), rng.uniform(-0.42, 0.50))) * asc
            pos = anchor + jitter
            sz = ((2.05 if is_sakura else 2.20) + rng.uniform(-0.32, 0.42)) * asc
            out_dir = (pos - crown_center).normalized()
            yaw = math.atan2(out_dir.y, out_dir.x) + rng.uniform(-0.85, 0.85) + ci * 1.12
            pitch = rng.uniform(0.32, 1.28)
            roll = rng.uniform(0.0, math.tau)
            add_curved_foliage_card(bm_l, uv_l, col_l, pos, sz, Euler((pitch, roll * 0.25, yaw), 'XYZ'), crown_center, is_sakura=is_sakura)

    mesh_l = bpy.data.meshes.new("Sakura_Blossoms" if is_sakura else "Green_Leaves")
    bm_l.to_mesh(mesh_l); bm_l.free()
    apply_spherical_normals(mesh_l, crown_center)
    obj_l = bpy.data.objects.new(mesh_l.name, mesh_l)
    obj_l.data.materials.append(mat_leaf)
    bpy.context.collection.objects.link(obj_l)

    bpy.ops.export_scene.gltf(
        filepath=out_glb, export_format='GLB', export_yup=True,
        export_normals=True, export_attributes=True,
        export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6,
    )
    print("EXPORTED_TREE:", out_glb, f"{os.path.getsize(out_glb)/1024:.1f} KB",
          "trunk_v:", len(mesh_t.vertices), "foliage_v:", len(mesh_l.vertices))

build_botanical_tree(OUT_SAKURA, is_sakura=True)
build_botanical_tree(OUT_GREEN,  is_sakura=False)
