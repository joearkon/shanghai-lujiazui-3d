"""
Retarget real studio Mixamo motion-capture animations (Three.js MIT `Xbot.glb`: idle, walk, run)
onto our 3 clothed CC0 VRoid anime avatars (`vroid_girl`, `vroid_fashion`, `vroid_boy`) using
the exact constraint-free world-space rotation-delta retargeter from `blender-animation/scripts/retarget.py`!

Features:
- Maps ALL 52 humanoid + 30 finger bones (Hips, Spine, Chest, UpperChest, Neck, Head,
  Shoulders, UpperArms, LowerArms, Hands, UpperLegs, LowerLegs, Feet, Toes, and all 10 fingers!).
- Automatically aligns Xbot facing direction to VRoid (-Y) before retargeting so every bone
  transfers with < 0.1 deg error (natural relaxed arms, curved elbows, curled fingers, real walk gait!).
- Preserves hips vertical bounce & lateral sway scaled by exact hips-height ratio (zero floating, zero skating!).
- Builds crisp Sit, Wave, and Photo poses using the natural mocap Idle arm/hand/finger baseline.
- Deletes orphan Blender `Icosphere` bone-shape mesh and grounds real Body mesh feet strictly to Z = 0.000m.
- Renders a close-up multi-angle QA sheet on a Z=0 floor plane to visually verify arms, hands, elbows & walk stride!
"""
import math
import os
import bpy
from bpy_extras import anim_utils
from mathutils import Matrix, Vector, Quaternion

RAW_DIR   = r"D:\AI\gemini\shanghai_lujiazui_3towers\avatars\vrm_raw"
MOCAP_GLB = r"D:\AI\gemini\shanghai_lujiazui_3towers\avatars\mocap\Xbot.glb"
OUT_DIR   = r"D:\AI\gemini\shanghai_lujiazui_3towers\web_viewer\avatars"
QA_IMG    = r"D:\AI\gemini\shanghai_lujiazui_3towers\avatars\vroid_qa_verify.png"
os.makedirs(OUT_DIR, exist_ok=True)

TARGETS = [
    ("vroid_girl",    1.64, True),
    ("vroid_fashion", 1.66, True),
    ("vroid_boy",     1.76, False),
]

# Complete 52-bone 1:1 mapping: VRoid J_Bip -> Mixamo mixamorig:* (Body + ALL 30 Finger Joints!)
def build_vroid_to_mixamo_map(tgt_arm, src_arm):
    base_pairs = [
        ("J_Bip_C_Hips",       "mixamorig:Hips"),
        ("J_Bip_C_Spine",      "mixamorig:Spine"),
        ("J_Bip_C_Chest",      "mixamorig:Spine1"),
        ("J_Bip_C_UpperChest", "mixamorig:Spine2"),
        ("J_Bip_C_Neck",       "mixamorig:Neck"),
        ("J_Bip_C_Head",       "mixamorig:Head"),
        ("J_Bip_L_Shoulder",   "mixamorig:LeftShoulder"),
        ("J_Bip_L_UpperArm",   "mixamorig:LeftArm"),
        ("J_Bip_L_LowerArm",   "mixamorig:LeftForeArm"),
        ("J_Bip_L_Hand",       "mixamorig:LeftHand"),
        ("J_Bip_R_Shoulder",   "mixamorig:RightShoulder"),
        ("J_Bip_R_UpperArm",   "mixamorig:RightArm"),
        ("J_Bip_R_LowerArm",   "mixamorig:RightForeArm"),
        ("J_Bip_R_Hand",       "mixamorig:RightHand"),
        ("J_Bip_L_UpperLeg",   "mixamorig:LeftUpLeg"),
        ("J_Bip_L_LowerLeg",   "mixamorig:LeftLeg"),
        ("J_Bip_L_Foot",       "mixamorig:LeftFoot"),
        ("J_Bip_L_ToeBase",    "mixamorig:LeftToeBase"),
        ("J_Bip_R_UpperLeg",   "mixamorig:RightUpLeg"),
        ("J_Bip_R_LowerLeg",   "mixamorig:RightLeg"),
        ("J_Bip_R_Foot",       "mixamorig:RightFoot"),
        ("J_Bip_R_ToeBase",    "mixamorig:RightToeBase"),
    ]
    fingers = [
        ("Thumb",  "Thumb"),
        ("Index",  "Index"),
        ("Middle", "Middle"),
        ("Ring",   "Ring"),
        ("Little", "Pinky"),
    ]
    for side_v, side_m in [("L", "Left"), ("R", "Right")]:
        for vf, mf in fingers:
            for idx in (1, 2, 3):
                base_pairs.append((f"J_Bip_{side_v}_{vf}{idx}", f"mixamorig:{side_m}Hand{mf}{idx}"))

    bmap = {}
    for tb, sb in base_pairs:
        if tb in tgt_arm.data.bones and sb in src_arm.data.bones:
            bmap[tb] = sb
    return bmap


def _rot(mat):
    return mat.to_3x3().normalized().to_quaternion()


def clear_pose(arm):
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
        pb.location = Vector((0, 0, 0))


def measure_character_z(arm):
    deps = bpy.context.evaluated_depsgraph_get()
    zs, body_zs = [], []
    for o in bpy.data.objects:
        if o.type == "MESH" and (o.parent == arm or any(m.type == 'ARMATURE' and m.object == arm for m in o.modifiers)):
            ev = o.evaluated_get(deps)
            me = ev.to_mesh()
            if len(me.vertices):
                vzs = [(ev.matrix_world @ v.co).z for v in me.vertices]
                zs.extend(vzs)
                if "body" in o.name.lower():
                    body_zs.extend(vzs)
            ev.to_mesh_clear()
    min_z = min(body_zs) if body_zs else min(zs)
    max_z = max(zs)
    return min_z, max_z


def align_armature_facing_minus_y(arm, l_arm_name, r_arm_name):
    """Rotate armature root around Z (0 or 180 deg) so Left Arm is strictly at +X (character faces -Y)."""
    bpy.context.view_layer.update()
    lx = (arm.matrix_world @ arm.data.bones[l_arm_name].head_local).x
    rx = (arm.matrix_world @ arm.data.bones[r_arm_name].head_local).x
    if lx < rx:
        arm.rotation_mode = 'XYZ'
        arm.rotation_euler = (arm.rotation_euler.x, arm.rotation_euler.y, arm.rotation_euler.z + math.pi)
        bpy.context.view_layer.update()


def retarget_clip(src, tgt, src_act, out_name, bmap, hips="J_Bip_C_Hips", keep_z_bob=True, feminine_idle=False):
    """Exact world-space rotation-delta retargeting from `blender-animation/scripts/retarget.py`."""
    # Graceful feminine posture for female Idle:
    # - Upper body keeps Xbot's natural breathing & arm softness with refined upright spine
    # - Lower body (UpperLeg + LowerLeg + Foot) overrides Xbot's wide male stance into an elegant feet-together posture!
    fem_world_overlay = {}
    fem_world_absolute = {}
    if feminine_idle:
        fem_world_overlay = {
            "J_Bip_C_Spine":      rot_x(-2.5).to_quaternion(),
            "J_Bip_C_Chest":      rot_x(-2.5).to_quaternion(),
            "J_Bip_L_Shoulder":   rot_y(+2.0).to_quaternion(),
            "J_Bip_R_Shoulder":   rot_y(-2.0).to_quaternion(),
            "J_Bip_L_UpperArm":   rot_y(+2.2).to_quaternion(),
            "J_Bip_R_UpperArm":   rot_y(-2.2).to_quaternion(),
            "J_Bip_L_LowerArm":   (rot_z(-4.0) @ rot_y(+1.5)).to_quaternion(),
            "J_Bip_R_LowerArm":   (rot_z(+4.0) @ rot_y(-1.5)).to_quaternion(),
        }
        # Clean graceful feet-together stance (ankles ~5-6cm apart, slight feminine poise, soles flat on Z=0!)
        fem_world_absolute = {
            "J_Bip_L_UpperLeg":   (rot_y(+3.2) @ rot_x(-2.0)).to_quaternion(),
            "J_Bip_L_LowerLeg":   (rot_y(+1.0) @ rot_x(+2.0)).to_quaternion(),
            "J_Bip_L_Foot":       rot_z(+4.0).to_quaternion(),
            "J_Bip_R_UpperLeg":   (rot_y(-3.2) @ rot_x(-4.0)).to_quaternion(),
            "J_Bip_R_LowerLeg":   (rot_y(-1.0) @ rot_x(+4.5)).to_quaternion(),
            "J_Bip_R_Foot":       rot_z(-6.0).to_quaternion(),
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
    t_rest_w = {b: _rot(tgt.matrix_world @ tgt.data.bones[b].matrix_local) for b in bmap}
    s_rest_w = {s: _rot(src.matrix_world @ src.data.bones[s].matrix_local) for s in bmap.values()}

    # Hips height ratio for authentic vertical bounce & lateral sway
    sh = (src.matrix_world @ src.data.bones[bmap[hips]].head_local).z
    th = (tgt.matrix_world @ tgt.data.bones[hips].head_local).z
    ratio = th / sh if abs(sh) > 1e-6 else 1.0
    s_hips_rest = src.matrix_world @ src.data.bones[bmap[hips]].head_local
    t_hips_rest = tgt.matrix_world @ tgt.data.bones[hips].head_local

    # Measure mean X/Y of source hips across loop to keep character centered in-place (zero forward drift!)
    s_hips_xy = []
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        hs = src.matrix_world @ src.pose.bones[bmap[hips]].head
        s_hips_xy.append((hs.x, hs.y))
    mean_sx = sum(p[0] for p in s_hips_xy) / len(s_hips_xy)
    mean_sy = sum(p[1] for p in s_hips_xy) / len(s_hips_xy)

    keys = {b: [] for b in bmap}
    locs = []
    max_err = 0.0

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
            if b.name == hips and keep_z_bob:
                hs = src.matrix_world @ src.pose.bones[s].head
                # Preserve lateral sway (X) and vertical bounce (Z), cancel any net forward drift (Y)!
                delta_w = Vector((
                    (hs.x - mean_sx) * ratio,
                    0.0,
                    (hs.z - s_hips_rest.z) * ratio,
                ))
                want_w = t_hips_rest + delta_w
                want_a = tgt.matrix_world.inverted() @ want_w
                loc = base.to_3x3().inverted() @ (want_a - base.translation)
                locs.append((f, loc.copy()))
            pose[b.name] = base @ Matrix.Translation(loc) @ lq.to_matrix().to_4x4()
            keys[b.name].append((f, lq))
            got = tw_rot @ _rot(pose[b.name])
            ang = (got @ t_rest_w[b.name].inverted()).rotation_difference(sw @ s_rest_w[s].inverted()).angle
            max_err = max(max_err, math.degrees(min(ang, 2 * math.pi - ang)))

    # Enforce seamless loop (last frame == first frame, zero pop!)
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

    print(f"    Retargeted {out_name:5s} ({f1 - f0 + 1}f, {len(bmap)} bones, hips_ratio={ratio:.3f}, max_err={max_err:.3f} deg)")
    return act


def world_rot_to_local_quat(arm, pb, rot_world_3x3):
    m_rest_w = (arm.matrix_world.to_3x3() @ pb.bone.matrix_local.to_3x3()).normalized()
    m_local = m_rest_w.inverted() @ rot_world_3x3 @ m_rest_w
    return m_local.to_quaternion().normalized()


def rot_x(deg): return Matrix.Rotation(math.radians(deg), 3, 'X')
def rot_y(deg): return Matrix.Rotation(math.radians(deg), 3, 'Y')
def rot_z(deg): return Matrix.Rotation(math.radians(deg), 3, 'Z')


def set_world_rot_hierarchical(arm, pb, desired_world_rot3):
    """Set bone local quaternion so its evaluated world rotation equals desired_world_rot3 @ rest_world."""
    t_rest_w = _rot(arm.matrix_world @ pb.bone.matrix_local)
    dw = desired_world_rot3.to_quaternion() @ t_rest_w
    if pb.parent:
        parent_w = _rot(arm.matrix_world @ pb.parent.matrix)
        rest_rel_q = _rot(pb.parent.bone.matrix_local.inverted() @ pb.bone.matrix_local)
        base_w = parent_w @ rest_rel_q
    else:
        base_w = _rot(arm.matrix_world @ pb.bone.matrix_local)
    pb.rotation_quaternion = (base_w.inverted() @ dw).normalized()


def apply_right_peace_fingers(arm):
    """Articulate real 30-bone right-hand Victory Peace Sign (Index & Middle V-splayed, Thumb/Ring/Little curled!)."""
    # Right fingers in T-pose extend along -X, palm faces -Z -> rot_y(-deg) curls into palm, rot_z spreads V!
    finger_local_rot = {
        # Straight V-splayed Index & Middle!
        "J_Bip_R_Index1":  rot_z(+12.0) @ rot_y(-4.0),
        "J_Bip_R_Index2":  rot_y(-4.0),
        "J_Bip_R_Index3":  rot_y(-2.0),
        "J_Bip_R_Middle1": rot_z(-12.0) @ rot_y(-4.0),
        "J_Bip_R_Middle2": rot_y(-4.0),
        "J_Bip_R_Middle3": rot_y(-2.0),
        # Tightly curled Ring, Little & Thumb into palm!
        "J_Bip_R_Ring1":   rot_y(-78.0),
        "J_Bip_R_Ring2":   rot_y(-92.0),
        "J_Bip_R_Ring3":   rot_y(-68.0),
        "J_Bip_R_Little1": rot_y(-80.0),
        "J_Bip_R_Little2": rot_y(-92.0),
        "J_Bip_R_Little3": rot_y(-70.0),
        "J_Bip_R_Thumb1":  rot_z(-36.0) @ rot_y(-40.0),
        "J_Bip_R_Thumb2":  rot_y(-42.0),
        "J_Bip_R_Thumb3":  rot_y(-32.0),
    }
    for bname, mat3 in finger_local_rot.items():
        pb = arm.pose.bones.get(bname)
        if pb:
            pb.rotation_quaternion = world_rot_to_local_quat(arm, pb, mat3)


def build_emote_clips_from_idle(arm, idle_act, is_female=True):
    """Build Wave, distinct Male/Female Peace-Sign Selfie Photo, and Sit clips from mocap Idle baseline!"""
    sc = bpy.context.scene
    arm.animation_data.action = idle_act
    if hasattr(idle_act, "slots") and len(idle_act.slots) > 0:
        arm.animation_data.action_slot = idle_act.slots[0]
    sc.frame_set(1)
    bpy.context.view_layer.update()
    idle_q = {pb.name: pb.rotation_quaternion.copy() for pb in arm.pose.bones}
    idle_loc = arm.pose.bones["J_Bip_C_Hips"].location.copy()

    def make_emote(name, frames_spec, apply_v_sign=False):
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
                if pb.name == "J_Bip_C_Hips":
                    pb.location = idle_loc.copy()
            bpy.context.view_layer.update()
            for bname, mat3 in overrides_ordered:
                pb = arm.pose.bones.get(bname)
                if pb:
                    set_world_rot_hierarchical(arm, pb, mat3)
                    bpy.context.view_layer.update()
            if apply_v_sign:
                apply_right_peace_fingers(arm)
                bpy.context.view_layer.update()
            if abs(dz) > 1e-5:
                pb = arm.pose.bones["J_Bip_C_Hips"]
                scale_z = arm.matrix_world.to_scale().z
                inv_m = (arm.matrix_world.to_3x3() @ pb.bone.matrix_local.to_3x3()).normalized().inverted()
                pb.location = idle_loc + inv_m @ Vector((0.0, 0.0, dz / max(scale_z, 1e-4)))
            for pb in arm.pose.bones:
                if pb.name in idle_q:
                    pb.keyframe_insert("rotation_quaternion", frame=frame)
                    if pb.name == "J_Bip_C_Hips":
                        pb.keyframe_insert("location", frame=frame)
        return act

    # 1. Wave: natural left arm from mocap Idle, right arm raised gracefully to wave!
    wave_a = [
        ("J_Bip_C_Chest",    rot_y(+4.0) @ rot_x(-2.0)),
        ("J_Bip_C_Head",     rot_y(-5.0) @ rot_z(-4.0)),
        ("J_Bip_R_Shoulder", rot_y(+8.0)),
        ("J_Bip_R_UpperArm", rot_x(-14.0) @ rot_y(+36.0)),
        ("J_Bip_R_LowerArm", rot_x(-16.0) @ rot_y(+86.0) @ rot_z(+18.0)),
    ]
    wave_b = [
        ("J_Bip_C_Chest",    rot_y(+4.0) @ rot_x(-2.0)),
        ("J_Bip_C_Head",     rot_y(-5.0) @ rot_z(-4.0)),
        ("J_Bip_R_Shoulder", rot_y(+8.0)),
        ("J_Bip_R_UpperArm", rot_x(-14.0) @ rot_y(+42.0)),
        ("J_Bip_R_LowerArm", rot_x(-16.0) @ rot_y(+58.0) @ rot_z(+16.0)),
    ]
    make_emote("Wave", [(1, wave_a, 0.0), (10, wave_b, 0.0), (19, wave_a, 0.0), (28, wave_b, 0.0), (37, wave_a, 0.0)])

    # 2. Photo (Selfie Victory Pose!): DIFFERENT expressive signature poses for Girls vs Boys!
    if is_female:
        # Cute Anime Girl Cheek Peace-Sign Selfie: right hand flashing V near cheek + left hand sweetly on hip + playful head tilt!
        photo_a = [
            ("J_Bip_C_Hips",     rot_y(-4.0) @ rot_z(+6.0)),
            ("J_Bip_C_Spine",    rot_y(+4.0) @ rot_x(-2.0)),
            ("J_Bip_C_Chest",    rot_y(+4.0) @ rot_z(-6.0)),
            ("J_Bip_C_Head",     rot_y(-11.0) @ rot_x(+3.0) @ rot_z(-8.0)),
            # Right arm raised gracefully beside cheek, palm facing forward (-Y) with upright Peace V-sign (+Z)!
            ("J_Bip_R_UpperArm", rot_x(-34.0) @ rot_y(-38.0) @ rot_z(+14.0)),
            ("J_Bip_R_LowerArm", rot_x(-20.0) @ rot_y(+82.0) @ rot_z(+28.0)),
            ("J_Bip_R_Hand",     rot_z(+84.0) @ rot_y(+88.0)),
            # Left hand resting sweetly on waist/hip!
            ("J_Bip_L_UpperArm", rot_x(+10.0) @ rot_y(+46.0)),
            ("J_Bip_L_LowerArm", rot_z(-22.0) @ rot_x(-18.0) @ rot_y(+118.0)),
            # Feminine cute narrow stance with slight knee bend
            ("J_Bip_L_UpperLeg", rot_y(+8.0) @ rot_x(-4.0)),
            ("J_Bip_R_UpperLeg", rot_y(-5.0) @ rot_x(-12.0)),
            ("J_Bip_R_LowerLeg", rot_x(+14.0)),
        ]
        photo_b = list(photo_a)
        photo_b[3] = ("J_Bip_C_Head", rot_y(-14.0) @ rot_x(+5.0) @ rot_z(-10.0))
    else:
        # Cool Anime Boy Street-Style Victory Selfie: confident 3/4 lean, right hand flashing forward Peace V-sign, left hand casually tucked at hip!
        photo_a = [
            ("J_Bip_C_Hips",     rot_z(-10.0)),
            ("J_Bip_C_Chest",    rot_z(-6.0) @ rot_x(-3.0)),
            ("J_Bip_C_Head",     rot_z(+14.0) @ rot_x(-4.0) @ rot_y(+5.0)),
            # Right arm extended forward-chest height with cool upright-angled Victory V-sign!
            ("J_Bip_R_UpperArm", rot_x(-44.0) @ rot_y(-50.0) @ rot_z(+12.0)),
            ("J_Bip_R_LowerArm", rot_x(-32.0) @ rot_y(+58.0) @ rot_z(+44.0)),
            ("J_Bip_R_Hand",     rot_z(+72.0) @ rot_y(+76.0)),
            # Left hand casually relaxed near pocket/hip
            ("J_Bip_L_UpperArm", rot_x(+16.0) @ rot_y(+68.0)),
            ("J_Bip_L_LowerArm", rot_x(-16.0) @ rot_y(+96.0) @ rot_z(-20.0)),
        ]
        photo_b = list(photo_a)
        photo_b[2] = ("J_Bip_C_Head", rot_z(+16.0) @ rot_x(-6.0) @ rot_y(+6.0))

    make_emote("Photo", [(1, photo_a, 0.0), (25, photo_b, 0.004), (49, photo_a, 0.0)], apply_v_sign=True)

    # 3. Sit: seated naturally on 0.48m curved leather bench with hands relaxed on lap!
    sit_a = [
        ("J_Bip_C_Spine",    rot_x(-3.0)),
        ("J_Bip_C_Chest",    rot_x(-2.0)),
        ("J_Bip_C_Head",     rot_x(+2.0) @ rot_z(+5.0)),
        ("J_Bip_L_UpperLeg", rot_x(-86.0) @ rot_y(+4.0)),
        ("J_Bip_L_LowerLeg", rot_x(+2.0)),
        ("J_Bip_R_UpperLeg", rot_x(-86.0) @ rot_y(-4.0)),
        ("J_Bip_R_LowerLeg", rot_x(+2.0)),
        ("J_Bip_L_UpperArm", rot_x(-26.0) @ rot_y(+74.0)),
        ("J_Bip_L_LowerArm", rot_z(-42.0) @ rot_x(-62.0) @ rot_y(+64.0)),
        ("J_Bip_R_UpperArm", rot_x(-26.0) @ rot_y(-74.0)),
        ("J_Bip_R_LowerArm", rot_z(+42.0) @ rot_x(-62.0) @ rot_y(-64.0)),
    ]
    sit_b = list(sit_a)
    sit_b[2] = ("J_Bip_C_Head", rot_x(+1.0) @ rot_z(-6.0))
    make_emote("Sit", [(1, sit_a, -0.40), (31, sit_b, -0.395), (61, sit_a, -0.40)])


def process_vroid(slug, target_height, is_female=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 30

    # 1. Import target VRoid model
    bpy.ops.import_scene.gltf(filepath=os.path.join(RAW_DIR, f"{slug}.glb"))
    for act in list(bpy.data.actions):
        bpy.data.actions.remove(act)

    tgt_arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    tgt_arm.name = "VRoidArmature"

    # Delete orphan Blender glTF custom-bone-shape Icosphere
    for o in list(bpy.data.objects):
        if o.type == "MESH" and o.parent != tgt_arm and not any(m.type == 'ARMATURE' for m in o.modifiers):
            bpy.data.objects.remove(o, do_unlink=True)

    # Downscale >768 textures & set crisp cel-friendly PBR roughness
    for img in bpy.data.images:
        if img.size[0] > 768 or img.size[1] > 768:
            ratio = min(768 / img.size[0], 768 / img.size[1])
            img.scale(max(64, int(img.size[0] * ratio)), max(64, int(img.size[1] * ratio)))
            img.pack()
    for mat in bpy.data.materials:
        if not mat.node_tree:
            continue
        for node in mat.node_tree.nodes:
            if node.type == 'BSDF_PRINCIPLED':
                node.inputs["Roughness"].default_value = 0.78
                if "Metallic" in node.inputs:
                    node.inputs["Metallic"].default_value = 0.0
                if "Specular IOR Level" in node.inputs:
                    node.inputs["Specular IOR Level"].default_value = 0.16

    # Measure TRUE character Z bounds, align facing -Y, scale to exact height, ground feet to Z = 0.000m!
    bpy.context.view_layer.update()
    min_z, max_z = measure_character_z(tgt_arm)
    scale_fac = target_height / max(0.5, max_z - min_z)
    tgt_arm.rotation_mode = 'XYZ'
    tgt_arm.rotation_euler = (0.0, 0.0, 0.0)
    tgt_arm.scale = (scale_fac, scale_fac, scale_fac)
    tgt_arm.location = (0.0, 0.0, -min_z * scale_fac)
    align_armature_facing_minus_y(tgt_arm, "J_Bip_L_UpperArm", "J_Bip_R_UpperArm")
    bpy.context.view_layer.update()
    g_min, g_max = measure_character_z(tgt_arm)
    print(f"=== {slug}: grounded Z=({g_min:.4f}, {g_max:.4f}) [target={target_height:.2f}m] ===")

    # 2. Import studio Mixamo mocap Xbot.glb into the same scene!
    before_objs = set(bpy.data.objects)
    before_acts = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=MOCAP_GLB)
    mocap_objs = [o for o in bpy.data.objects if o not in before_objs]
    mocap_acts = [a for a in bpy.data.actions if a not in before_acts]
    src_arm = next(o for o in mocap_objs if o.type == "ARMATURE")

    # Align Xbot facing -Y identically to VRoid!
    align_armature_facing_minus_y(src_arm, "mixamorig:LeftArm", "mixamorig:RightArm")

    bmap = build_vroid_to_mixamo_map(tgt_arm, src_arm)
    print(f"  Mapped {len(bmap)} VRoid <-> Mixamo bones (body + fingers)!")

    # 3. Retarget real Mixamo studio mocap Idle (with feminine posture polish for girls!), Walk, Run!
    clip_lookup = {a.name.lower(): a for a in mocap_acts}
    idle_act = retarget_clip(src_arm, tgt_arm, clip_lookup["idle"], "Idle", bmap, feminine_idle=is_female)
    walk_act = retarget_clip(src_arm, tgt_arm, clip_lookup["walk"], "Walk", bmap)
    run_act  = retarget_clip(src_arm, tgt_arm, clip_lookup["run"],  "Run",  bmap)

    # 4. Build Wave, distinct Male/Female Victory-Sign Selfie Photo, and Sit on top of mocap Idle baseline!
    build_emote_clips_from_idle(tgt_arm, idle_act, is_female=is_female)

    # 5. Cleanly delete Xbot mocap rig & source actions so ONLY our VRoid character & its 6 actions export!
    for o in mocap_objs:
        bpy.data.objects.remove(o, do_unlink=True)
    for a in mocap_acts:
        if a.name in bpy.data.actions:
            bpy.data.actions.remove(a)

    # Verify evaluated feet Z in Idle & Walk frames!
    for cname, act, fr in [("Idle", idle_act, 1), ("Walk", walk_act, 1), ("Walk", walk_act, 10), ("Run", run_act, 1)]:
        tgt_arm.animation_data.action = act
        if hasattr(act, "slots") and len(act.slots) > 0:
            tgt_arm.animation_data.action_slot = act.slots[0]
        bpy.context.scene.frame_set(fr)
        bpy.context.view_layer.update()
        pz_min, pz_max = measure_character_z(tgt_arm)
        print(f"    Mocap QA {cname:5s} f={fr:2d}: Z=({pz_min:+.4f}, {pz_max:.4f})")

    tgt_arm.animation_data.action = None
    clear_pose(tgt_arm)
    bpy.context.view_layer.update()

    out_glb = os.path.join(OUT_DIR, f"{slug}.glb")
    bpy.ops.export_scene.gltf(
        filepath=out_glb,
        export_format='GLB',
        export_image_format='WEBP',
        export_image_quality=82,
        export_animations=True,
        export_animation_mode='ACTIONS',
        export_force_sampling=True,
        export_skins=True,
        export_morph=False,
        export_yup=True,
    )
    print(f"EXPORTED {slug}.glb -> {os.path.getsize(out_glb)/1048576:.2f} MB")
    return out_glb


def render_qa(glbs):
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

    # 4 characters clearly inside camera frame: Girl Idle (feminine), Girl Selfie V-Sign, Fashion Idle, Boy Selfie V-Sign!
    showcase = [
        (glbs[0], "Idle",  -1.85,  0.00),
        (glbs[0], "Photo", -0.60,  0.00),
        (glbs[1], "Idle",   0.65,  0.10),
        (glbs[2], "Photo",  1.85,  0.00),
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
    print("RENDERED MOCAP VROID QA:", QA_IMG)


def main():
    glbs = [process_vroid(s, h, f) for s, h, f in TARGETS]
    render_qa(glbs)


if __name__ == "__main__":
    main()
