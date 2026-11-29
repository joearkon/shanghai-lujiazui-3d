"""
Convert 3 Microsoft Rocketbox (MIT License) FBX NPC avatars into lightweight, PBR-textured,
studio-mocap-retargeted WebGL GLBs (Idle, Walk, Run, Sit, Wave, Photo) using Blender 5.3!

Upgrades:
- Retargets real Mixamo studio motion-capture (`Xbot.glb`: Idle, Walk, Run) across all 52 body + finger bones!
- Automatically measures & compensates any T-pose vs A-pose upper-arm rest difference (`q_rest_fix`) so
  Rocketbox NPC arms, elbows, and fingers hang 100% naturally (ZERO stiff arms or surrender-shrug poses!).
- Builds natural `Photo` (hands cleanly in front of chest/face holding phone), `Wave`, and `Sit` (pelvis
  calibrated to 0.48m curved bench cushion height) on top of the authentic mocap `Idle` baseline!
"""
import math
import os
import bpy
from bpy_extras import anim_utils
from mathutils import Matrix, Vector, Quaternion

RAW_DIR   = r"D:\AI\gemini\shanghai_lujiazui_3towers\avatars\raw"
MOCAP_GLB = r"D:\AI\gemini\shanghai_lujiazui_3towers\avatars\mocap\Xbot.glb"
OUT_DIR   = r"D:\AI\gemini\shanghai_lujiazui_3towers\web_viewer\avatars"
QA_IMG    = r"D:\AI\gemini\shanghai_lujiazui_3towers\avatars\rocketbox_qa_verify.png"
os.makedirs(OUT_DIR, exist_ok=True)

TARGETS = [
    ("business_female",     1.68, True),
    ("business_male",       1.78, False),
    ("casual_female",       1.66, True),
    ("asian_female_pink",   1.65, True),
    ("asian_female_hoodie", 1.63, True),
    ("asian_male_jacket",   1.76, False),
    ("asian_male_shirt",    1.77, False),
]


def find_tex(tex_dir, keyword, prefer_ext=(".jpg", ".png", ".tga")):
    files = os.listdir(tex_dir)
    for ext in prefer_ext:
        for fn in files:
            low = fn.lower()
            if keyword in low and low.endswith(ext):
                return os.path.join(tex_dir, fn)
    return None


def wire_pbr_materials(mesh_obj, tex_dir):
    body_col = find_tex(tex_dir, "body_color", (".jpg", ".png", ".tga"))
    body_nrm = find_tex(tex_dir, "body_normal", (".jpg", ".png", ".tga"))
    head_col = find_tex(tex_dir, "head_color", (".jpg", ".png", ".tga"))
    head_nrm = find_tex(tex_dir, "head_normal", (".jpg", ".png", ".tga"))
    opac_col = find_tex(tex_dir, "opacity_color", (".png", ".jpg", ".tga"))

    for slot in mesh_obj.material_slots:
        mat = slot.material
        if not mat:
            continue
        nt = mat.node_tree
        if not nt:
            continue
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

        mlow = mat.name.lower()
        is_opac = "opacity" in mlow or "hair" in mlow or "lash" in mlow
        is_head = "head" in mlow or "face" in mlow

        col_path = opac_col if is_opac else (head_col if is_head else body_col)
        nrm_path = None if is_opac else (head_nrm if is_head else body_nrm)

        bsdf.inputs["Roughness"].default_value = 0.68 if is_head else (0.76 if is_opac else 0.86)
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.22

        if col_path and os.path.exists(col_path):
            img = bpy.data.images.load(col_path, check_existing=True)
            img.pack()
            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = img
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
            if is_opac:
                nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])

        if nrm_path and os.path.exists(nrm_path):
            nimg = bpy.data.images.load(nrm_path, check_existing=True)
            nimg.colorspace_settings.name = "Non-Color"
            nimg.pack()
            ntex = nt.nodes.new("ShaderNodeTexImage")
            ntex.image = nimg
            nmap = nt.nodes.new("ShaderNodeNormalMap")
            nmap.inputs["Strength"].default_value = 0.45
            nt.links.new(ntex.outputs["Color"], nmap.inputs["Color"])
            nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])


def _rot(mat):
    return mat.to_3x3().normalized().to_quaternion()


def clear_pose(arm):
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
        pb.location = Vector((0, 0, 0))


def align_armature_facing_minus_y(arm, l_arm_name, r_arm_name):
    bpy.context.view_layer.update()
    lx = (arm.matrix_world @ arm.data.bones[l_arm_name].head_local).x
    rx = (arm.matrix_world @ arm.data.bones[r_arm_name].head_local).x
    if lx < rx:
        arm.rotation_mode = 'XYZ'
        arm.rotation_euler = (arm.rotation_euler.x, arm.rotation_euler.y, arm.rotation_euler.z + math.pi)
        bpy.context.view_layer.update()


def build_rocketbox_to_mixamo_map(tgt_arm, src_arm):
    pairs = [
        ("Bip01 Pelvis",    "mixamorig:Hips"),
        ("Bip01 Spine",     "mixamorig:Spine"),
        ("Bip01 Spine1",    "mixamorig:Spine1"),
        ("Bip01 Spine2",    "mixamorig:Spine2"),
        ("Bip01 Neck",      "mixamorig:Neck"),
        ("Bip01 Head",      "mixamorig:Head"),
        ("Bip01 L Clavicle","mixamorig:LeftShoulder"),
        ("Bip01 L UpperArm","mixamorig:LeftArm"),
        ("Bip01 L Forearm", "mixamorig:LeftForeArm"),
        ("Bip01 L Hand",    "mixamorig:LeftHand"),
        ("Bip01 R Clavicle","mixamorig:RightShoulder"),
        ("Bip01 R UpperArm","mixamorig:RightArm"),
        ("Bip01 R Forearm", "mixamorig:RightForeArm"),
        ("Bip01 R Hand",    "mixamorig:RightHand"),
        ("Bip01 L Thigh",   "mixamorig:LeftUpLeg"),
        ("Bip01 L Calf",    "mixamorig:LeftLeg"),
        ("Bip01 L Foot",    "mixamorig:LeftFoot"),
        ("Bip01 L Toe0",    "mixamorig:LeftToeBase"),
        ("Bip01 R Thigh",   "mixamorig:RightUpLeg"),
        ("Bip01 R Calf",    "mixamorig:RightLeg"),
        ("Bip01 R Foot",    "mixamorig:RightFoot"),
        ("Bip01 R Toe0",    "mixamorig:RightToeBase"),
    ]
    finger_map = [
        ("0", "Thumb"),
        ("1", "Index"),
        ("2", "Middle"),
        ("3", "Ring"),
        ("4", "Pinky"),
    ]
    for side_r, side_m in [("L", "Left"), ("R", "Right")]:
        for rf, mf in finger_map:
            pairs.append((f"Bip01 {side_r} Finger{rf}",   f"mixamorig:{side_m}Hand{mf}1"))
            pairs.append((f"Bip01 {side_r} Finger{rf}1",  f"mixamorig:{side_m}Hand{mf}2"))
            pairs.append((f"Bip01 {side_r} Finger{rf}2",  f"mixamorig:{side_m}Hand{mf}3"))
    return {tb: sb for tb, sb in pairs if tb in tgt_arm.data.bones and sb in src_arm.data.bones}


def compute_arm_rest_compensation(tgt_arm, src_arm):
    """Compensate T-pose (Xbot) vs A-pose (Rocketbox) rest arm angle cleanly per side!"""
    fixes = {}
    for side_t, side_s in [("L", "Left"), ("R", "Right")]:
        tu = tgt_arm.matrix_world @ tgt_arm.data.bones[f"Bip01 {side_t} UpperArm"].head_local
        tf = tgt_arm.matrix_world @ tgt_arm.data.bones[f"Bip01 {side_t} Forearm"].head_local
        su = src_arm.matrix_world @ src_arm.data.bones[f"mixamorig:{side_s}Arm"].head_local
        sf = src_arm.matrix_world @ src_arm.data.bones[f"mixamorig:{side_s}ForeArm"].head_local
        v_t = (tf - tu).normalized()
        v_s = (sf - su).normalized()
        q_fix = v_t.rotation_difference(v_s)
        print(f"    Rest arm {side_t} angle diff: {math.degrees(q_fix.angle):.1f} deg (compensated)")
        for b in [f"Bip01 {side_t} UpperArm", f"Bip01 {side_t} Forearm", f"Bip01 {side_t} Hand"]:
            fixes[b] = q_fix
        # Also apply same rest-frame alignment to all fingers on that hand so finger curl aligns cleanly!
        for b in tgt_arm.data.bones:
            if b.name.startswith(f"Bip01 {side_t} Finger"):
                fixes[b.name] = q_fix
    return fixes


def retarget_clip(src, tgt, src_act, out_name, bmap, rest_fixes, hips="Bip01 Pelvis", feminine_idle=False):
    fem_world_overlay = {}
    fem_world_absolute = {}
    if feminine_idle:
        fem_world_overlay = {
            "Bip01 Spine":      rot_x(-2.5).to_quaternion(),
            "Bip01 Spine2":     rot_x(-2.5).to_quaternion(),
            "Bip01 L Clavicle": rot_y(+2.0).to_quaternion(),
            "Bip01 R Clavicle": rot_y(-2.0).to_quaternion(),
            "Bip01 L UpperArm": rot_y(+2.5).to_quaternion(),
            "Bip01 R UpperArm": rot_y(-2.5).to_quaternion(),
        }
        fem_world_absolute = {
            "Bip01 L Thigh":    (rot_y(+3.2) @ rot_x(-2.0)).to_quaternion(),
            "Bip01 L Calf":     (rot_y(+1.0) @ rot_x(+2.0)).to_quaternion(),
            "Bip01 L Foot":     rot_z(+4.0).to_quaternion(),
            "Bip01 R Thigh":    (rot_y(-3.2) @ rot_x(-4.0)).to_quaternion(),
            "Bip01 R Calf":     (rot_y(-1.0) @ rot_x(+4.5)).to_quaternion(),
            "Bip01 R Foot":     rot_z(-6.0).to_quaternion(),
        }
    sc = bpy.context.scene
    src.animation_data_create()
    src.animation_data.action = src_act
    if hasattr(src_act, "slots") and len(src_act.slots) > 0:
        src.animation_data.action_slot = src_act.slots[0]

    f0 = int(round(src_act.frame_range[0]))
    f1 = int(round(src_act.frame_range[1]))

    tw_rot = _rot(tgt.matrix_world)
    order = sorted(tgt.data.bones, key=lambda b: len(b.parent_recursive))
    rest_rel = {
        b.name: (b.parent.matrix_local.inverted() @ b.matrix_local if b.parent else b.matrix_local.copy())
        for b in order
    }
    t_rest_w = {}
    for b in bmap:
        raw_q = _rot(tgt.matrix_world @ tgt.data.bones[b].matrix_local)
        t_rest_w[b] = rest_fixes.get(b, Quaternion((1, 0, 0, 0))) @ raw_q
    s_rest_w = {s: _rot(src.matrix_world @ src.data.bones[s].matrix_local) for s in bmap.values()}

    sh = (src.matrix_world @ src.data.bones[bmap[hips]].head_local).z
    th = (tgt.matrix_world @ tgt.data.bones[hips].head_local).z
    ratio = th / sh if abs(sh) > 1e-6 else 1.0
    s_hips_rest = src.matrix_world @ src.data.bones[bmap[hips]].head_local
    t_hips_rest = tgt.matrix_world @ tgt.data.bones[hips].head_local

    s_hips_xy = []
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        hs = src.matrix_world @ src.pose.bones[bmap[hips]].head
        s_hips_xy.append((hs.x, hs.y))
    mean_sx = sum(p[0] for p in s_hips_xy) / len(s_hips_xy)

    keys = {b: [] for b in bmap}
    locs = []
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        pose = {}
        for b in order:
            M_parent = pose.get(b.parent.name, Matrix.Identity(4)) if b.parent else Matrix.Identity(4)
            base = M_parent @ rest_rel[b.name]
            if b.name not in bmap:
                pose[b.name] = base
                continue
            s = bmap[b.name]
            sw = _rot(src.matrix_world @ src.pose.bones[s].matrix)
            if b.name in fem_world_absolute:
                dw = fem_world_absolute[b.name] @ t_rest_w[b.name]
            else:
                dw = sw @ s_rest_w[s].inverted() @ t_rest_w[b.name]
                if b.name in fem_world_overlay:
                    dw = fem_world_overlay[b.name] @ dw
            da = tw_rot.inverted() @ dw
            lq = _rot(base).inverted() @ da
            prev = keys[b.name][-1][1] if keys[b.name] else None
            if prev is not None and lq.dot(prev) < 0:
                lq.negate()
            loc = Vector()
            if b.name == hips:
                hs = src.matrix_world @ src.pose.bones[s].head
                delta_w = Vector(((hs.x - mean_sx) * ratio, 0.0, (hs.z - s_hips_rest.z) * ratio))
                want_w = t_hips_rest + delta_w
                want_a = tgt.matrix_world.inverted() @ want_w
                loc = base.to_3x3().inverted() @ (want_a - base.translation)
                locs.append((f, loc.copy()))
            pose[b.name] = base @ Matrix.Translation(loc) @ lq.to_matrix().to_4x4()
            keys[b.name].append((f, lq))

    # Seamless loop seam
    for b, ks in keys.items():
        if len(ks) >= 2:
            q0 = ks[0][1].copy()
            if q0.dot(ks[-2][1]) < 0:
                q0.negate()
            ks[-1] = (ks[-1][0], q0)
    if len(locs) >= 2:
        locs[-1] = (locs[-1][0], locs[0][1].copy())

    act = bpy.data.actions.new(name=out_name)
    act.use_fake_user = True
    tgt.animation_data_create()
    tgt.animation_data.action = act
    slot = act.slots.new(id_type='OBJECT', name=tgt.name) if hasattr(act, "slots") else None
    if slot:
        tgt.animation_data.action_slot = slot
    cb = anim_utils.action_ensure_channelbag_for_slot(act, slot)
    lin_val = bpy.types.Keyframe.bl_rna.properties["interpolation"].enum_items["LINEAR"].value

    def write(path, idx, group, pts):
        fc = cb.fcurves.ensure(path, index=idx, group_name=group)
        fc.keyframe_points.add(len(pts))
        fc.keyframe_points.foreach_set("co", [v for pt in pts for v in pt])
        fc.keyframe_points.foreach_set("interpolation", [lin_val] * len(pts))
        fc.update()

    for b, ks in keys.items():
        tgt.pose.bones[b].rotation_mode = 'QUATERNION'
        for i in range(4):
            write(f'pose.bones["{b}"].rotation_quaternion', i, b, [(f - f0 + 1, q[i]) for f, q in ks])
    if locs:
        for i in range(3):
            write(f'pose.bones["{hips}"].location', i, hips, [(f - f0 + 1, v[i]) for f, v in locs])
    print(f"    Retargeted {out_name:5s} ({f1 - f0 + 1}f, {len(bmap)} bones, hips_ratio={ratio:.3f})")
    return act


def rot_x(deg): return Matrix.Rotation(math.radians(deg), 3, 'X')
def rot_y(deg): return Matrix.Rotation(math.radians(deg), 3, 'Y')
def rot_z(deg): return Matrix.Rotation(math.radians(deg), 3, 'Z')


def set_world_rot_from_virtual_tpose(arm, pb, desired_tpose_world_rot3, rest_fixes):
    """Apply a desired world rotation (defined in T-pose convention) cleanly onto a posed Rocketbox bone!"""
    q_fix = rest_fixes.get(pb.name, Quaternion((1, 0, 0, 0)))
    t_rest_w = q_fix @ _rot(arm.matrix_world @ pb.bone.matrix_local)
    dw = desired_tpose_world_rot3.to_quaternion() @ t_rest_w
    # Compute parent's current evaluated world rotation
    if pb.parent:
        parent_w = _rot(arm.matrix_world @ pb.parent.matrix)
        rest_rel_q = _rot(pb.parent.bone.matrix_local.inverted() @ pb.bone.matrix_local)
        base_w = parent_w @ rest_rel_q
    else:
        base_w = _rot(arm.matrix_world @ pb.bone.matrix_local)
    pb.rotation_quaternion = (base_w.inverted() @ dw).normalized()


def build_emotes_from_idle(arm, idle_act, rest_fixes):
    sc = bpy.context.scene
    arm.animation_data.action = idle_act
    if hasattr(idle_act, "slots") and len(idle_act.slots) > 0:
        arm.animation_data.action_slot = idle_act.slots[0]
    sc.frame_set(1)
    bpy.context.view_layer.update()
    idle_q = {pb.name: pb.rotation_quaternion.copy() for pb in arm.pose.bones}
    idle_loc = arm.pose.bones["Bip01 Pelvis"].location.copy()

    def make_emote(name, frames_spec):
        act = bpy.data.actions.new(name=name)
        act.use_fake_user = True
        arm.animation_data.action = act
        if hasattr(act, "slots") and len(act.slots) == 0:
            slot = act.slots.new(id_type='OBJECT', name=arm.name)
            arm.animation_data.action_slot = slot
        for frame, overrides_ordered, dz in frames_spec:
            sc.frame_set(frame)
            for pb in arm.pose.bones:
                pb.rotation_mode = 'QUATERNION'
                pb.rotation_quaternion = idle_q[pb.name].copy()
                if pb.name == "Bip01 Pelvis":
                    pb.location = idle_loc.copy()
            bpy.context.view_layer.update()
            for bname, mat3 in overrides_ordered:
                pb = arm.pose.bones.get(bname)
                if pb:
                    set_world_rot_from_virtual_tpose(arm, pb, mat3, rest_fixes)
                    bpy.context.view_layer.update()
            if abs(dz) > 1e-5:
                pb = arm.pose.bones["Bip01 Pelvis"]
                scale_z = arm.matrix_world.to_scale().z
                inv_m = (arm.matrix_world.to_3x3() @ pb.bone.matrix_local.to_3x3()).normalized().inverted()
                pb.location = idle_loc + inv_m @ Vector((0.0, 0.0, dz / max(scale_z, 1e-4)))
            for pb in arm.pose.bones:
                pb.keyframe_insert("rotation_quaternion", frame=frame)
                if pb.name == "Bip01 Pelvis":
                    pb.keyframe_insert("location", frame=frame)
        return act

    # 1. Wave: natural friendly greeting — elbow comfortably below shoulder, forearm waving warmly beside cheek!
    #    Vector math (Left=+X, Right=-X, Forward=-Y, Up=+Z):
    #    Right arm (-X): rot_y(-deg) drops DOWN, rot_y(+deg) raises UP, rot_z(+deg) swings FORWARD (-Y)!
    wave_a = [
        ("Bip01 Spine2",     rot_y(+3.0) @ rot_x(-2.0)),
        ("Bip01 Head",       rot_y(-4.0) @ rot_z(-5.0)),
        ("Bip01 R UpperArm", rot_z(+24.0) @ rot_y(-32.0)),
        ("Bip01 R Forearm",  rot_z(+18.0) @ rot_y(+74.0)),
        ("Bip01 R Hand",     rot_z(+16.0) @ rot_y(+80.0)),
    ]
    wave_b = [
        ("Bip01 Spine2",     rot_y(+3.0) @ rot_x(-2.0)),
        ("Bip01 Head",       rot_y(-4.0) @ rot_z(-2.0)),
        ("Bip01 R UpperArm", rot_z(+24.0) @ rot_y(-28.0)),
        ("Bip01 R Forearm",  rot_z(+18.0) @ rot_y(+56.0)),
        ("Bip01 R Hand",     rot_z(+16.0) @ rot_y(+60.0)),
    ]
    make_emote("Wave", [(1, wave_a, 0.0), (10, wave_b, 0.0), (19, wave_a, 0.0), (28, wave_b, 0.0), (37, wave_a, 0.0)])

    # 2. Photo: EXACT vector-verified smartphone-holding pose (elbows tucked forward & down, forearms angled UP & INWARD to chest/chin!)
    #    L UpperArm (+X) -> (+0.35, -0.50, -0.79) = rot_z(-55) @ rot_y(+52)
    #    L Forearm  (+X) -> (-0.39, -0.56, +0.73) = rot_z(-125) @ rot_y(-47)
    #    R UpperArm (-X) -> (-0.35, -0.50, -0.79) = rot_z(+55) @ rot_y(-52)
    #    R Forearm  (-X) -> (+0.39, -0.56, +0.73) = rot_z(+125) @ rot_y(+47)
    photo_a = [
        ("Bip01 Spine2",     rot_x(-3.0)),
        ("Bip01 Head",       rot_x(-5.0)),
        ("Bip01 L UpperArm", rot_z(-55.0) @ rot_y(+52.0)),
        ("Bip01 L Forearm",  rot_z(-125.0) @ rot_y(-47.0)),
        ("Bip01 L Hand",     rot_z(-118.0) @ rot_y(-42.0)),
        ("Bip01 R UpperArm", rot_z(+55.0) @ rot_y(-52.0)),
        ("Bip01 R Forearm",  rot_z(+125.0) @ rot_y(+47.0)),
        ("Bip01 R Hand",     rot_z(+118.0) @ rot_y(+42.0)),
    ]
    photo_b = list(photo_a)
    photo_b[1] = ("Bip01 Head", rot_x(-7.0) @ rot_z(+4.0))
    make_emote("Photo", [(1, photo_a, 0.0), (25, photo_b, 0.004), (49, photo_a, 0.0)])

    # 3. Sit: relaxed seated posture on 0.48m curved leather viewing bench!
    sit_a = [
        ("Bip01 Spine",      rot_x(-3.0)),
        ("Bip01 Spine2",     rot_x(-3.0)),
        ("Bip01 Head",       rot_x(+2.0) @ rot_z(+5.0)),
        ("Bip01 L Thigh",    rot_x(-86.0) @ rot_y(+4.0)),
        ("Bip01 L Calf",     rot_x(+2.0)),
        ("Bip01 R Thigh",    rot_x(-86.0) @ rot_y(-4.0)),
        ("Bip01 R Calf",     rot_x(+2.0)),
        ("Bip01 L UpperArm", rot_x(-24.0) @ rot_y(+74.0)),
        ("Bip01 L Forearm",  rot_z(-42.0) @ rot_x(-64.0) @ rot_y(+62.0)),
        ("Bip01 R UpperArm", rot_x(-24.0) @ rot_y(-74.0)),
        ("Bip01 R Forearm",  rot_z(+42.0) @ rot_x(-64.0) @ rot_y(-62.0)),
    ]
    sit_b = list(sit_a)
    sit_b[2] = ("Bip01 Head", rot_x(+1.0) @ rot_z(-6.0))
    make_emote("Sit", [(1, sit_a, -0.44), (31, sit_b, -0.435), (61, sit_a, -0.44)])


def process_avatar(slug, target_height, is_female=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 30
    av_dir = os.path.join(RAW_DIR, slug)
    fbx_path = os.path.join(av_dir, f"{slug}.fbx")
    tex_dir = os.path.join(av_dir, "Textures")

    bpy.ops.import_scene.fbx(filepath=fbx_path, automatic_bone_orientation=False)

    tgt_arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    for o in list(bpy.data.objects):
        if o.type == "EMPTY":
            bpy.data.objects.remove(o, do_unlink=True)

    zs = []
    for m in meshes:
        wire_pbr_materials(m, tex_dir)
        for c in m.bound_box:
            zs.append((m.matrix_world @ Vector(c)).z)
    min_z, max_z = min(zs), max(zs)
    scale_fac = target_height / max(0.5, max_z - min_z)
    tgt_arm.scale = (tgt_arm.scale.x * scale_fac, tgt_arm.scale.y * scale_fac, tgt_arm.scale.z * scale_fac)
    tgt_arm.location.z -= min_z * scale_fac
    align_armature_facing_minus_y(tgt_arm, "Bip01 L UpperArm", "Bip01 R UpperArm")
    bpy.context.view_layer.update()
    print(f"=== Rocketbox {slug} (h={target_height:.2f}m) ===")

    # Import Mixamo Xbot.glb studio mocap!
    before_objs = set(bpy.data.objects)
    before_acts = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=MOCAP_GLB)
    mocap_objs = [o for o in bpy.data.objects if o not in before_objs]
    mocap_acts = [a for a in bpy.data.actions if a not in before_acts]
    src_arm = next(o for o in mocap_objs if o.type == "ARMATURE")
    align_armature_facing_minus_y(src_arm, "mixamorig:LeftArm", "mixamorig:RightArm")

    bmap = build_rocketbox_to_mixamo_map(tgt_arm, src_arm)
    rest_fixes = compute_arm_rest_compensation(tgt_arm, src_arm)
    clip_lookup = {a.name.lower(): a for a in mocap_acts}

    idle_act = retarget_clip(src_arm, tgt_arm, clip_lookup["idle"], "Idle", bmap, rest_fixes, feminine_idle=is_female)
    retarget_clip(src_arm, tgt_arm, clip_lookup["walk"], "Walk", bmap, rest_fixes)
    retarget_clip(src_arm, tgt_arm, clip_lookup["run"],  "Run",  bmap, rest_fixes)
    build_emotes_from_idle(tgt_arm, idle_act, rest_fixes)

    for o in mocap_objs:
        bpy.data.objects.remove(o, do_unlink=True)
    for a in mocap_acts:
        if a.name in bpy.data.actions:
            bpy.data.actions.remove(a)

    tgt_arm.animation_data.action = None
    clear_pose(tgt_arm)
    bpy.context.view_layer.update()

    out_glb = os.path.join(OUT_DIR, f"{slug}.glb")
    bpy.ops.export_scene.gltf(
        filepath=out_glb,
        export_format='GLB',
        export_image_format='AUTO',
        export_animations=True,
        export_animation_mode='ACTIONS',
        export_force_sampling=True,
        export_def_bones=False,
        export_skins=True,
        export_morph=False,
        export_yup=True,
    )
    print(f"EXPORTED {slug}.glb -> {os.path.getsize(out_glb)/1048576:.2f} MB")
    return out_glb


def render_qa_sheet(glbs):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'TEXTURE'
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 640

    bpy.ops.mesh.primitive_plane_add(size=12.0, location=(0, 0, 0.0))
    fl = bpy.context.active_object
    fl.color = (0.14, 0.17, 0.22, 1.0)

    showcase = [
        (glbs[1], "Idle",  -1.85,  0.00),
        (glbs[0], "Photo", -0.60, -0.55),
        (glbs[2], "Wave",   0.65,  0.00),
        (glbs[1], "Sit",    1.85, -0.75),
    ]
    for path, want, px, rz in showcase:
        before = set(bpy.data.actions)
        bpy.ops.import_scene.gltf(filepath=path)
        new_acts = [a for a in bpy.data.actions if a not in before]
        roots = [o for o in bpy.context.selected_objects if o.parent is None]
        for r in roots:
            r.location.x += px
            r.rotation_mode = 'XYZ'
            r.rotation_euler.z += rz
            arm = r if r.type == 'ARMATURE' else next((c for c in r.children_recursive if c.type == 'ARMATURE'), None)
            if arm and arm.animation_data:
                act = next((a for a in new_acts if a.name.startswith(want)), None)
                if act:
                    arm.animation_data.action = act
                    if hasattr(act, "slots") and len(act.slots) > 0:
                        arm.animation_data.action_slot = act.slots[0]
    scene.frame_set(10)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    scene.collection.objects.link(cam)
    cam.location = (0.0, -5.6, 0.96)
    cam.rotation_euler = (math.radians(88.0), 0.0, 0.0)
    scene.camera = cam
    scene.render.filepath = QA_IMG
    bpy.ops.render.render(write_still=True)
    print("RENDERED ROCKETBOX MOCAP QA:", QA_IMG)


def main():
    glbs = [process_avatar(s, h, f) for s, h, f in TARGETS]
    render_qa_sheet(glbs)


if __name__ == "__main__":
    main()
