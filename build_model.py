# -*- coding: utf-8 -*-
"""
三模組鍵盤無損整合骨架 — 概念模型 (Blender 參數化腳本)

在 Blender 內執行:  p = r"<repo>/build_model.py"; exec(open(p, encoding="utf-8").read(), {"__file__": p, "__name__": "__main__"})
單位: 1 Blender unit = 1 mm (scene scale_length = 0.001)
座標: X 向右, Y 向後 (遠離使用者), Z 向上; Muse65 前左下角 = 原點

狀態標記:
  KNOWN   = 使用者提供的規格
  ASSUMED = 概念建模用暫定值, 非實測, 必須實測後替換
  UNKNOWN = 目前無資料 (以 ASSUMED 值暫代)
  DESIGN  = 設計參數 (可依測試件調整)
  DERIVED = 由其他參數計算
這是概念版本, 尚未經實體裝配驗證, 不可直接正式列印。
"""
import bpy, bmesh, math, json, os
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree

OUT = os.path.dirname(os.path.abspath(__file__))
P = {}


def prm(key, value, status, note=""):
    P[key] = {"value": value, "status": status, "note": note}
    return value


# ------------------------------------------------------------------ 參數
U = 19.05
# Muse65
M_W = prm("muse_width", 310.0, "KNOWN")
M_D = prm("muse_depth", 112.0, "KNOWN")
M_HT = prm("muse_total_height_with_caps", 39.0, "KNOWN", "約 39")
M_TILT_DEG = prm("muse_native_tilt_deg", 6.5, "KNOWN", "原廠規格: 原生 6.5° 傾角")
M_HF = prm("muse_case_front_height", 19.0, "KNOWN*", "原廠標示高度 19 mm, 推定為前緣外殼高度 (待確認)")
M_HB = prm("muse_case_back_height", round(M_HF + M_D * math.tan(math.radians(M_TILT_DEG)), 2), "DERIVED",
           "= 前緣 + 112 × tan 6.5° (後緣高出 12.76 mm)")
M_CAP = prm("muse_cap_protrusion", round(M_HT - M_HB, 2), "DERIVED", "= 總高 39 - 外殼後緣高度")
prm("muse_weight_kg", 1.2, "KNOWN", "原廠規格")
prm("muse_profile", "前 19 / 後 31.76 / 深 112, 底面平", "KNOWN", "使用者確認的側面剖面")
M_BAND = prm("muse_top_band_height", 10.0, "ASSUMED", "上段深色頂框的垂直高度 (照片估計), 待實測")
M_STEP = prm("muse_lower_body_inset", 1.5, "ASSUMED", "下段淺色下殼相對上框往內縮的深度 (UNKNOWN, 照片無法量測), 四周相同")
M_FD = prm("muse_foot_diameter_legacy", 10.0, "DESIGN", "僅供 TPU 杯壁厚推導 (原圓形腳墊假設, 已改為長條腳墊)")
M_FH = prm("muse_foot_height", 1.5, "ASSUMED", "腳墊厚度 UNKNOWN (使用者資料: 未知)")
# 底部凸起 / 裝飾配重區 (使用者由網路照片推估)
M_FLAT = prm("muse_bottom_front_flat_depth", 41.6, "USER_EST", "前方水平底面深度 (水平面交界線)")
M_BUMP = prm("muse_bottom_bump_xy", [292.0, 60.0], "USER_EST", "底部凸起 292×60, 左右內縮 9, 後緣內縮 10.4")
M_BUMP_X0 = (M_W - M_BUMP[0]) / 2
M_BUMP_Y1 = M_FLAT + M_BUMP[1]
M_BUMP_H = prm("muse_bottom_bump_max_height", 6.3, "USER_EST", "凸起後緣最大高度; 凸起底面與前方水平面同平面")
M_RELIEF = M_BUMP_H / M_BUMP[1]          # 凸起外側 (左右 9 mm / 後 10.4 mm) 底面往後上升的斜率
prm("muse_bottom_relief_slope_deg", round(math.degrees(math.atan(M_RELIEF)), 2), "DERIVED",
    "= atan(6.3/60); 若此斜面與頂面同為 6.5°, 凸起後緣應為 6.84 mm")
# 止滑墊 (長條圓角, 圓角半徑 = 寬/2): (中心x, 中心y, 長, 寬)
M_FEET_R = prm("muse_feet_rear", {"L": 30.0, "W": 6.0, "R": 3.0, "side_inset": 14.0, "rear_inset": 12.0}, "USER_EST")
M_FEET_F = prm("muse_feet_front", {"L": 24.0, "W": 5.0, "R": 2.5, "side_inset": 4.0, "front_inset": 4.0}, "USER_EST")
M_KMF = prm("muse_key_area_front_margin", 8.0, "ASSUMED")
M_USBX = prm("muse_usb_x_from_left", 155.0, "ASSUMED", "接口橫向位置 UNKNOWN, 依附圖約置中; Muse65 改用直插線, 線材垂直往後")
M_USBZ = prm("muse_usb_z_above_case_bottom", 9.0, "ASSUMED")
prm("muse_glass_back_zone", "底部凸起 292×60 (X 9–301, Y 41.6–101.6), 腳墊除外; 其餘底面亦不受力", "USER_EST",
    "凸起區 = 裝飾配重 / 玻璃背板; 骨架只經由原廠腳墊受力")
# 功能鍵盤
F_W = prm("fn_width", 255.1, "KNOWN")
F_D = prm("fn_depth", 27.1, "KNOWN")
F_HT = prm("fn_total_height", 28.5, "KNOWN", "誤差 ±1")
F_HC = prm("fn_case_height", 18.0, "ASSUMED")
F_USBZ = prm("fn_usb_z_above_bottom", 9.0, "ASSUMED")
prm("fn_usb_side", "right", "KNOWN", "原廠規格圖 USB 在左端; 鍵盤前後無高低差, 使用者確認旋轉 180° 使用 → USB 在右側")
prm("fn_bottom_feet", "未知", "UNKNOWN", "以軟墊整面承托暫代")
prm("fn_native_tilt_deg", 0.0, "KNOWN", "原生無傾角; 由骨架斜面墊成與 Muse65 相同 6.5°")
# F20
N_W = prm("f20_width", 80.0, "KNOWN", "約")
N_D = prm("f20_depth", 118.0, "KNOWN", "使用者三視圖")
N_HT = prm("f20_total_height_with_caps", 41.0, "KNOWN", "使用者三視圖 (外殼底到後排鍵帽頂, 不含腳墊: ASSUMED)")
N_HF = prm("f20_case_front_height", 15.0, "KNOWN", "左側視圖")
N_HB = prm("f20_case_back_height", 27.0, "KNOWN", "左側視圖")
N_NAT = math.atan((N_HB - N_HF) / N_D)
prm("f20_native_tilt_deg", round(math.degrees(N_NAT), 2), "DERIVED", "= atan(12/118); 圖上鍵帽線標約 5.5°")
N_CAP = prm("f20_cap_protrusion", N_HT - N_HB, "DERIVED", "= 總高 41 - 後緣 27")
N_FD = prm("f20_foot_diameter", 9.0, "KNOWN", "底視圖 Ø9")
N_FH = prm("f20_foot_height", 1.5, "ASSUMED", "厚度 UNKNOWN")
N_FI = prm("f20_foot_inset", 8.0, "USER_EST", "腳墊中心距邊緣, 由底視圖比例推估")
N_USBX = prm("f20_usb_x_from_left", 11.0, "USER_EST", "USB-C 在後側靠左, 由俯視圖比例推估")
N_USBZ = prm("f20_usb_z_above_case_bottom", 15.0, "ASSUMED", "高度 UNKNOWN; 須高於後下倒角")
N_CHF = prm("f20_front_bottom_chamfer_YxZ", [6.0, 4.0], "ASSUMED", "左側視圖前下倒角, 由比例推估")
N_CHR = prm("f20_rear_bottom_chamfer_YxZ", [9.0, 8.0], "ASSUMED", "左側視圖後下倒角, 由比例推估")
N_ARCH = prm("f20_side_recess_y_from_front_and_height", [25.6, 95.9, 12.0], "ASSUMED", "側面凹槽 (圖示約 68 mm 長), 深度 1 mm ASSUMED")
# 骨架設計參數
GAP = prm("gap_muse_f20", 3.0, "DESIGN", "目標 2–4")
BW = prm("beam_width", 18.0, "DESIGN", "15–20")
BT = prm("beam_thickness", 3.5, "DESIGN", "3–4")
LW = prm("long_beam_width", 16.0, "DESIGN")
TOL = prm("tolerance_per_side", 0.4, "DESIGN")
TPU = prm("tpu_pad_thickness", 1.2, "DESIGN", "1–1.5")
POCKET = prm("foot_pocket_depth", 1.0, "DESIGN")
CUP_OD = prm("tpu_cup_od", 14.0, "DESIGN")
CUP_H = prm("tpu_cup_height", 2.5, "DESIGN")
CLIP_T = prm("clip_wall_thickness", 2.0, "DESIGN")
CLIP_OVER = prm("clip_cover_case_lower_edge", 3.0, "DESIGN", "只接觸外殼下緣 3 mm")
CLIP_L = prm("clip_length", 12.0, "DESIGN")
CH_W = prm("channel_inner_width", 8.0, "DESIGN", "6–8")
CH_DP = prm("channel_inner_depth", 6.0, "DESIGN", "5–6, 取上限讓線材完全低於槽壁")
CH_WALL = prm("channel_wall", 1.8, "DESIGN")
CH_FL = prm("channel_floor", 1.5, "DESIGN")
CAB_D = prm("usb_cable_od", 4.0, "ASSUMED")
BEND_R = prm("cable_bend_radius", 15.0, "ASSUMED", "≥ 約 4×線徑, 依實際線材規格")
P90 = prm("usb_c_90deg_plug_WxDxH", [12.0, 11.0, 7.0], "ASSUMED", "功能列用 90° USB-C (往後出線)")
PST = prm("usb_c_straight_plug_len_body_relief", [15.0, 10.0], "ASSUMED")
PST_WH = prm("usb_c_straight_plug_WxH", [12.0, 7.0], "ASSUMED")
INS = prm("usb_insertion_margin", 2.0, "DESIGN")
BED = prm("printer_bed", 256.0, "ASSUMED", "列印平台尺寸 UNKNOWN")
FN_GAP = prm("gap_muse_fn", 1.0, "DESIGN", "功能列前下緣貼齊 Muse65 後側, 留 1 mm 避免硬碰硬")
FN_P90_EXIT = prm("fn_usb_90deg_cable_exit_from_port_face", 7.0, "ASSUMED", "功能列用 90° USB-C, 線材往後 (+Y) 出")
DESK = prm("anti_slip_pad_protrusion", 2.0, "DESIGN", "TPU 止滑墊凸出骨架底面高度 = 骨架離桌面")
PAD_D = prm("anti_slip_pad_diameter", 9.0, "DESIGN", "TPU 止滑墊, 壓入凹槽, 不用背膠")
KICK_LIFT = prm("kickstand_lift_stage1", 7.5, "DESIGN", "第一段 (內腳) 展開後在後方支撐梁處的加高量")
KICK_LIFT2 = prm("kickstand_lift_stage2", 11.3, "DESIGN", "第二段 (U 形外框腳) 加高量; 受收納座長度限制 (不能碰右上蓋後裙邊)")
KICK_W = prm("kickstand_outer_width", 18.0, "DESIGN", "U 形外框腳總寬 (樣式參考使用者鍵盤的兩段式腳架)")
KICK_RAIL = prm("kickstand_outer_rail", 2.5, "DESIGN", "外框側邊寬")
KICK_XBAR = prm("kickstand_outer_crossbar", 1.5, "DESIGN", "外框尖端橫桿寬 (包止滑條)")
KICK_T = prm("kickstand_thickness", 3.0, "DESIGN")
KICK_PIN = prm("kickstand_pin_diameter", 3.0, "DESIGN", "Ø3 PETG 列印插銷 (圓帽 + 開口倒鉤, 卡在收納座外側); 腳架孔 Ø3.3, 收納座孔 Ø3.2")
KICK_PIN_HW = prm("kickstand_pin_head", {"head_r": 2.5, "head_t": 1.0, "lip_r": 1.9, "lip_t": 0.8, "slot": 0.8,
                                         "slot_len": 5.0, "flat": 0.3}, "DESIGN",
                  "插銷: 圓帽 Ø5×1 / 倒鉤 Ø3.8×0.8 / 開口 0.8×5 / 底部削平 0.3 (躺著列印)")
KICK_BARREL_R = prm("kickstand_barrel_radius", 2.6, "DESIGN", "鉸鏈筒半徑, 銷孔 Ø3.3 外留約 0.95 mm 壁厚")
KICK_ANG = prm("kickstand_acute_angle_deg", 80.0, "DESIGN", "展開後腳與骨架底面的銳角, 位於後側 (腳轉過垂直, 尖端略在鉸鏈後方)")
KICK_HY = prm("kickstand_hinge_y", 136.2, "DESIGN", "鉸鏈在收納座後端 (尖端朝前); 收納座後端不碰右上蓋後裙邊, 前端不伸到 F20 下方")
KICK_BOOT = prm("kickstand_tip_boot", {"flap": 0.8, "end": 1.0, "len": 4.0}, "DESIGN",
                "TPU 尖端止滑套 (U 形套在腳架尖端, 兩側開口): 側片厚 / 底厚 / 包覆長度")
KICK_DETENT = prm("kickstand_detent", {"bump_r": 0.5, "bump_h": 0.5, "dimple_r": 0.6, "off": 3.2, "inner_off": 4.4}, "DESIGN",
                  "鉸鏈筒兩端凸點 → 收納座側壁凹坑 (收起 / 展開各一); 凸點比間隙多 0.1 mm, 靠變形卡住")
KICK_DEPLOYED = False
RISER_RIM = prm("riser_frame_member", 4.0, "DESIGN", "F1–F12 支撐骨架的柱/梁寬度")
RISER_RIM_BOTTOM = prm("riser_bottom_rail", 5.0, "DESIGN", "底部橫桿高度, 涵蓋 Muse65 後側限位襯墊")
SPLIT_X = prm("frame_split_x", 200.0, "DESIGN", "左右骨架分段: 對接 + 上下夾扣件 (前梁/後梁各一組)")
JGAP = prm("frame_butt_gap", 0.2, "DESIGN", "左右段對接縫")
JC = prm("joint_clamp", {"L": 30.0, "W": 14.0, "recess": 1.0, "plate": 1.5, "pin_d": 2.4, "lip_d": 3.0, "lip_h": 0.6,
                         "slot": 0.8, "pin_dx": 8.0, "pin_dy": 3.5},
         "DESIGN", "上下夾扣件: 骨架上下各挖 1 mm 凹槽, 1.5 mm 上下板嵌入; 下板 4 支開口卡扣銷穿過骨架卡入上板沉孔. "
                   "拆: 用尖嘴鉗捏合銷頭或細起子壓下銷頭再抬起上板")

# ------------------------------------------------------------------ 推導
Z_SEAT = BT - POCKET + TPU                      # 腳墊底面高度
M_Z0 = Z_SEAT + M_FH                            # Muse 外殼底
M_TILT = math.atan((M_HB - M_HF) / M_D)         # = 6.5°
A = M_TILT                                      # 三把鍵盤共用的打字傾角 (腳架收起時)
TAN_A, COS_A, SIN_A = math.tan(A), math.cos(A), math.sin(A)
N_X0 = M_W + GAP


def muse_cap_top(y):
    """Muse65 鍵帽頂面所在平面 (往後延伸可用來對齊其他鍵盤)"""
    return M_Z0 + M_HF + M_CAP + y * TAN_A


def tilt_matrix(py, pz, ang=None):
    """以 (y=py, z=pz) 的 X 方向直線為軸旋轉 ang (預設 6.5°)"""
    return Matrix.Translation((0, py, pz)) @ Matrix.Rotation(A if ang is None else ang, 4, 'X') @ Matrix.Translation((0, -py, -pz))


# F20: 原生前 15 / 後 27 (約 5.8°); 骨架只補差額 N_DELTA, 以前下緣為軸, 讓鍵帽面也是 6.5°
N_DELTA = A - N_NAT
SIN_D, COS_D, TAN_D = math.sin(N_DELTA), math.cos(N_DELTA), math.tan(N_DELTA)
_h0 = N_HF + N_CAP                                       # 前排鍵帽頂離外殼底
N_Z0_PLANE = M_Z0 + M_HF + M_CAP - _h0 * (COS_D + SIN_D * TAN_A)   # 鍵帽面與 Muse65 共面所需高度
F20_CLEAR = prm("f20_rigid_clearance_min", 1.0, "DESIGN", "F20 外殼底與骨架硬質件最小間隙")
F20_CUP_FLOOR = prm("f20_pocket_floor_z", 1.0, "DESIGN", "腳墊凹槽底下至少留 1 mm 骨架")
N_Z0_MIN = max(BT + F20_CLEAR, F20_CUP_FLOOR + TPU + N_FH - (N_FI - N_FD / 2) * SIN_D)
N_Z0 = max(N_Z0_PLANE, N_Z0_MIN)
prm("f20_keycap_above_muse_plane", round(N_Z0 - N_Z0_PLANE, 2), "DERIVED",
    "F20 前排鍵帽比 Muse65 高 (29 vs 26.24 mm 離各自外殼底); 骨架已無法再降")
M_N = tilt_matrix(0.0, N_Z0, N_DELTA)
N_TILT = N_NAT + N_DELTA
# 功能鍵盤: 置中於標準全尺寸 F1–F12 (2u..15u) 範圍; 原生平的, 以前下緣為軸抬成 6.5°
m_margin_x = (M_W - 16 * U) / 2
fx_center = m_margin_x + 8.5 * U
FX0 = fx_center - F_W / 2
FX1 = FX0 + F_W
FY0 = M_D + FN_GAP + F_HC * SIN_A               # 前下緣 (傾斜後外殼前上緣與 Muse65 後側保持 FN_GAP)
FY1L = FY0 + F_D                                # 平放座標中的後緣
FYCL = FY0 + F_D / 2                            # 平放座標中的中心
FY1 = FY0 + F_D * COS_A                         # 傾斜後下緣後端
FYC = FY0 + F_D / 2 * COS_A


def fn_bottom(y):
    return FZ0 + (y - FY0) * TAN_A


def fn_plane(y, h):
    """功能列外殼內高度 h 處 (平行底面) 的平面"""
    return FZ0 + h / COS_A + (y - FY0) * TAN_A


MUSE_KO_ZTOP = M_Z0 + M_USBZ + PST_WH[1] / 2 + 1  # Muse 插頭禁區頂面
FZ0_PLANE = M_Z0 + M_HF + M_CAP + FY0 * TAN_A - F_HT / COS_A
FZ0 = max(FZ0_PLANE, MUSE_KO_ZTOP + 0.3)        # 功能列前下緣須高過 Muse 插頭
M_F = tilt_matrix(FY0, FZ0)
F_TOP = fn_plane(FYC, F_HT)
F_TOP_PLANE = muse_cap_top(FYC)
prm("fn_bottom_front_z", round(FZ0, 2), "DERIVED", "取 [對齊 Muse 鍵帽平面] 與 [Muse 插頭禁區頂 +0.3] 較高者")

# ------------------------------------------------------------------ 清理舊模型 (只刪除本腳本建立的 KBS 集合)
def purge_collection(c):
    for ch in list(c.children):
        purge_collection(ch)
    for o in list(c.objects):
        d = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if d is not None and d.users == 0:
            if isinstance(d, bpy.types.Mesh):
                bpy.data.meshes.remove(d)
            elif isinstance(d, bpy.types.Curve):
                bpy.data.curves.remove(d)
    bpy.data.collections.remove(c)


if "KBS" in bpy.data.collections:
    purge_collection(bpy.data.collections["KBS"])

sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'
sc.unit_settings.scale_length = 0.001
sc.unit_settings.length_unit = 'MILLIMETERS'

root = bpy.data.collections.new("KBS")
sc.collection.children.link(root)
COLL = {}
for n in ["KBS_Keyboards", "KBS_Skeleton_PETG", "KBS_Soft_TPU", "KBS_Cable_Mgmt", "KBS_KeepOut", "KBS_Cables", "KBS_Temp"]:
    c = bpy.data.collections.new(n)
    root.children.link(c)
    COLL[n] = c

# ------------------------------------------------------------------ 材質
def mat(name, rgb, metal=0.0, rough=0.5, alpha=1.0, emit=None):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Alpha"].default_value = alpha
    if alpha < 1:
        try:
            m.surface_render_method = 'BLENDED'
        except Exception:
            pass
    m.diffuse_color = (*rgb, alpha)
    return m


def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


MAT = {
    "muse_case": mat("KBS_Muse_Case_SakuraMetal", srgb("#D9A5B5"), 0.85, 0.32),
    "muse_case_low": mat("KBS_Muse_LowerBody_Sakura", srgb("#EBC6D1"), 0.6, 0.38),
    "muse_cap": mat("KBS_Keycap_Cream", srgb("#FBF3EA"), 0.0, 0.55),
    "muse_cap2": mat("KBS_Keycap_Sakura", srgb("#F2C9D5"), 0.0, 0.55),
    "fn_case": mat("KBS_Fn_Case", srgb("#D9CFC7"), 0.0, 0.5),
    "f20_case": mat("KBS_F20_Case", srgb("#EFE7E0"), 0.2, 0.45),
    "foot": mat("KBS_Rubber_Foot", srgb("#2A2A2A"), 0.0, 0.9),
    "petg": mat("KBS_PETG_Cream", srgb("#F4E9DD"), 0.0, 0.4),
    "petg_pink": mat("KBS_PETG_Sakura", srgb("#F2C9D5"), 0.0, 0.35),
    "tpu": mat("KBS_TPU_White", srgb("#FFFFFF"), 0.0, 0.8, 0.85),
    "strip": mat("KBS_TPU_Strip_Beige", srgb("#E8D9B0"), 0.0, 0.85),
    "keepout": mat("KBS_KeepOut", srgb("#FF3030"), 0.0, 0.5, 0.25),
    "cab_fn": mat("KBS_Cable_Fn_Blue", srgb("#3A8FD0"), 0.0, 0.5),
    "cab_m": mat("KBS_Cable_Muse_Green", srgb("#5FAF7E"), 0.0, 0.5),
    "cab_n": mat("KBS_Cable_F20_Orange", srgb("#E0A04A"), 0.0, 0.5),
}

# ------------------------------------------------------------------ 幾何工具
def bm_box(bm, x0, x1, y0, y1, z0, z1, rot=None):
    c = Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    s = Vector((x1 - x0, y1 - y0, z1 - z0))
    bm_obox(bm, c, s, rot)


def bm_obox(bm, center, size, rot=None):
    q = (rot or Euler((0, 0, 0))).to_quaternion()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.LocRotScale(Vector(center), q, Vector(size)))


def bm_cyl(bm, cx, cy, r, z0, z1, seg=40):
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r,
                          depth=z1 - z0, matrix=Matrix.Translation((cx, cy, (z0 + z1) / 2)))


def bm_stadium(bm, cx, cy, L, W, z0, z1, seg=12):
    r = W / 2
    pts = []
    for side, xc in ((1, cx + L / 2 - r), (-1, cx - L / 2 + r)):
        for i in range(seg + 1):
            t = -math.pi / 2 + math.pi * i / seg + (0 if side == 1 else math.pi)
            pts.append((xc + r * math.cos(t), cy + r * math.sin(t)))
    bot = [bm.verts.new((x, y, z0)) for (x, y) in pts]
    top = [bm.verts.new((x, y, z1)) for (x, y) in pts]
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bm.faces.new(top)
    bm.faces.new(list(reversed(bot)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)


def make_obj(name, bm, coll, m, **props):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    COLL[coll].objects.link(ob)
    me.materials.append(m)
    for k, v in props.items():
        ob[k] = v
    return ob


def sakura_outline(cx, cy, R, n=200):
    """五瓣櫻花外形: 圓潤花瓣, 花瓣尖端有櫻花特有的小缺口"""
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        lobe = abs(math.cos(2.5 * t)) ** 0.5
        phi = ((t + math.pi / 2) % (2 * math.pi / 5)) - math.pi / 5   # 到最近花瓣中心的角距離
        notch = 1 - 0.16 * math.exp(-(phi / 0.07) ** 2)
        r = R * (0.42 + 0.58 * lobe) * notch
        a = t + math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def prim_obj(p):
    bm = bmesh.new()
    kind = p[0]
    if kind == "box":
        bm_box(bm, *p[1:])
    elif kind == "obox":
        bm_obox(bm, p[1], p[2], p[3])
    elif kind == "cyl":
        bm_cyl(bm, *p[1:])
    elif kind == "sakura":  # 櫻花形稜柱: (cx, cy, R, z0, z1[, slope]) ; slope = 沿 Y 的斜率 (貼合傾斜頂面)
        cx, cy, R, z0, z1 = p[1:6]
        k = p[6] if len(p) > 6 else 0.0
        pts = sakura_outline(cx, cy, R)
        top = [bm.verts.new((x, y, z1 + k * (y - cy))) for (x, y) in pts]
        bot = [bm.verts.new((x, y, z0 + k * (y - cy))) for (x, y) in pts]
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((bot[i], bot[j], top[j], top[i]))
        bm.faces.new(top)
        bm.faces.new(list(reversed(bot)))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    elif kind == "yslab":  # 沿 Y 線性變化的塊: (x0, x1, y0, y1, zb0, zb1, zt0, zt1) 底/頂在 y0、y1 的高度
        x0, x1, y0, y1, zb0, zb1, zt0, zt1 = p[1:]
        v = [bm.verts.new(c) for c in ((x0, y0, zb0), (x1, y0, zb0), (x1, y1, zb1), (x0, y1, zb1),
                                        (x0, y0, zt0), (x1, y0, zt0), (x1, y1, zt1), (x0, y1, zt1))]
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            bm.faces.new([v[i] for i in f])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    elif kind == "xprism":  # YZ 平面多邊形沿 X 擠出: (pts[(y,z)...], x0, x1)
        pts, x0, x1 = p[1:]
        a = [bm.verts.new((x0, y, z)) for (y, z) in pts]
        b = [bm.verts.new((x1, y, z)) for (y, z) in pts]
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            bm.faces.new((a[i], a[j], b[j], b[i]))
        bm.faces.new(a); bm.faces.new(list(reversed(b)))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    elif kind == "stadium":  # 長條圓角 (圓角半徑 = 寬/2), 長邊沿 X: (cx, cy, L, W, z0, z1)
        bm_stadium(bm, *p[1:])
    elif kind == "xcyl":   # 沿 X 軸的圓柱: (cy, cz, r, x0, x1)
        cy, cz, r, x0, x1 = p[1:]
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=32, radius1=r, radius2=r, depth=x1 - x0,
                              matrix=Matrix.Translation(((x0 + x1) / 2, cy, cz)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    return make_obj("tmp", bm, "KBS_Temp", MAT["petg"])


def solid(name, adds, subs, coll, m, **props):
    """以 Exact Boolean 合併基本形, 並套用"""
    objs_a = [prim_obj(p) for p in adds]
    objs_s = [prim_obj(p) for p in subs]
    base = objs_a[0]
    for o in objs_a[1:]:
        md = base.modifiers.new("u", 'BOOLEAN'); md.operation = 'UNION'; md.solver = 'EXACT'; md.object = o
    for o in objs_s:
        md = base.modifiers.new("d", 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.solver = 'EXACT'; md.object = o
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(base.evaluated_get(dg))
    for o in objs_a + objs_s:
        d = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.meshes.remove(d)
    me.name = name
    me.materials.clear(); me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    COLL[coll].objects.link(ob)
    for k, v in props.items():
        ob[k] = v
    return ob


def wedge(name, x0, y0, w, d, z0, hf, hb, m, **props):
    me = bpy.data.meshes.new(name)
    v = [(x0, y0, z0), (x0 + w, y0, z0), (x0 + w, y0 + d, z0), (x0, y0 + d, z0),
         (x0, y0, z0 + hf), (x0 + w, y0, z0 + hf), (x0 + w, y0 + d, z0 + hb), (x0, y0 + d, z0 + hb)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me.from_pydata(v, [], f)
    ob = bpy.data.objects.new(name, me)
    COLL["KBS_Keyboards"].objects.link(ob)
    me.materials.append(m)
    bv = ob.modifiers.new("bevel", 'BEVEL'); bv.width = 1.5; bv.segments = 3
    for k, val in props.items():
        ob[k] = val
    return ob


# ------------------------------------------------------------------ 鍵盤 (簡化)
def keycaps(name, rows, x0, y0, z_surface, tilt, cap_gap, cap_top, m, kb, accent=None):
    """rows: list of (y_center, [(x_start_u, width_u, accent?) ...]) ; 鍵帽寬 = w*U-1.2"""
    bm = bmesh.new()
    bm2 = bmesh.new()
    h = cap_top - cap_gap
    for yc, keys in rows:
        for k in keys:
            xs, wu, acc = k[:3]
            hu = k[3] if len(k) > 3 else 1          # 直向 2u 鍵 (往 +Y 延伸)
            cx = x0 + (xs + wu / 2) * U
            yk = yc + (hu - 1) / 2 * U
            zc = z_surface(yk) + (cap_gap + cap_top) / 2
            target = bm2 if (acc and accent) else bm
            bm_obox(target, (cx, yk, zc), (wu * U - 1.2, hu * U - 1.2, h), Euler((tilt, 0, 0)))
    o1 = make_obj(name, bm, "KBS_Keyboards", m, role="keyboard", kb=kb)
    if accent:
        make_obj(name + "_Accent", bm2, "KBS_Keyboards", accent, role="keyboard", kb=kb)
    else:
        bm2.free()
    return o1


def feet(name, pts, d, z0, z1, kb):
    bm = bmesh.new()
    for (x, y) in pts:
        bm_cyl(bm, x, y, d / 2, z0, z1, 24)
    return make_obj(name, bm, "KBS_Keyboards", MAT["foot"], role="keyboard", kb=kb)


# Muse65 (65%: 16u x 5 rows)
# 外殼分兩段: 上段深色頂框 (外框尺寸) + 下段淺色下殼 (四周內縮 M_STEP); 兩段交界有內縮深度
M_BACK = M_D - M_STEP                       # 下殼後表面 (後限位與 USB 接口所在)


def muse_band_bottom(y):
    return M_Z0 + M_HF - M_BAND + y * TAN_A


def tilted_band(name, x0, x1, y0, y1, zb, zt, m, **props):
    """底/頂皆為 y 的線性函數的塊 (用於 Muse 上框)"""
    me = bpy.data.meshes.new(name)
    v = [(x0, y0, zb(y0)), (x1, y0, zb(y0)), (x1, y1, zb(y1)), (x0, y1, zb(y1)),
         (x0, y0, zt(y0)), (x1, y0, zt(y0)), (x1, y1, zt(y1)), (x0, y1, zt(y1))]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me.from_pydata(v, [], f)
    ob = bpy.data.objects.new(name, me)
    COLL["KBS_Keyboards"].objects.link(ob)
    me.materials.append(m)
    bv = ob.modifiers.new("bevel", 'BEVEL'); bv.width = 1.2; bv.segments = 3
    for k, val in props.items():
        ob[k] = val
    return ob


tilted_band("Muse65_Case_TopBand", 0, M_W, 0, M_D, muse_band_bottom, lambda y: M_Z0 + M_HF + y * TAN_A,
            MAT["muse_case"], role="keyboard", kb="muse")
def muse_relief_z(y):
    """凸起區外側 (左右 / 後方) 的外殼底面高度: 前方水平面後緣起往後上升"""
    return M_Z0 + max(0.0, y - M_FLAT) * M_RELIEF


# 下殼: 斜頂楔形, 扣掉凸起區外側的底部斜面讓位 (側面看得到的三角形缺口)
_lb_x0, _lb_x1, _lb_y0, _lb_y1 = M_STEP, M_W - M_STEP, M_STEP, M_BACK
_ry = M_D + 1
_relief = [("yslab", _lb_x0 - 1, M_BUMP_X0, M_FLAT, _ry, M_Z0 - 1, M_Z0 - 1, M_Z0, muse_relief_z(_ry)),
           ("yslab", M_W - M_BUMP_X0, _lb_x1 + 1, M_FLAT, _ry, M_Z0 - 1, M_Z0 - 1, M_Z0, muse_relief_z(_ry)),
           ("yslab", _lb_x0 - 1, _lb_x1 + 1, M_BUMP_Y1, _ry, M_Z0 - 1, M_Z0 - 1, muse_relief_z(M_BUMP_Y1), muse_relief_z(_ry))]
solid("Muse65_Case_LowerBody",
      [("yslab", _lb_x0, _lb_x1, _lb_y0, _lb_y1, M_Z0, M_Z0,
        muse_band_bottom(_lb_y0) + 0.3, muse_band_bottom(_lb_y1) + 0.3)],
      _relief, "KBS_Keyboards", MAT["muse_case_low"], role="keyboard", kb="muse")
mx0 = m_margin_x
rows_u = [
    [(1.25, True), (1.25, True), (1.25, True), (6.25, False), (1.25, True), (1.25, True), ("gap", 0.5), (1, True), (1, True), (1, True)],
    [(2.25, True)] + [(1, False)] * 10 + [(1.75, True), (1, True), (1, True)],
    [(1.75, True)] + [(1, False)] * 11 + [(2.25, True), (1, True)],
    [(1.5, True)] + [(1, False)] * 12 + [(1.5, True), (1, True)],
    [(1, True)] + [(1, False)] * 12 + [(2, True), (1, True)],
]
rows = []
for r, keys in enumerate(rows_u):
    yc = M_KMF + (r + 0.5) * U
    xs = 0.0
    lst = []
    for k in keys:
        if k[0] == "gap":
            xs += k[1]; continue
        lst.append((xs, k[0], k[1])); xs += k[0]
    rows.append((yc, lst))
keycaps("Muse65_Keycaps", rows, mx0, 0, lambda y: M_Z0 + M_HF + (M_HB - M_HF) * y / M_D, M_TILT, 3.0, M_CAP,
        MAT["muse_cap"], "muse", MAT["muse_cap2"])
# Muse 止滑墊: (cx, cy, L, W); 前 2 顆在前方水平面, 後 2 顆在凸起區左右後角
_fr, _ff = M_FEET_R, M_FEET_F
_rcy = M_D - _fr["rear_inset"] - _fr["W"] / 2
_fcy = _ff["front_inset"] + _ff["W"] / 2
M_FEET_S = [(_ff["side_inset"] + _ff["L"] / 2, _fcy, _ff["L"], _ff["W"]),
            (M_W - _ff["side_inset"] - _ff["L"] / 2, _fcy, _ff["L"], _ff["W"]),
            (_fr["side_inset"] + _fr["L"] / 2, _rcy, _fr["L"], _fr["W"]),
            (M_W - _fr["side_inset"] - _fr["L"] / 2, _rcy, _fr["L"], _fr["W"])]
M_FEET = [(cx, cy) for (cx, cy, _, _) in M_FEET_S]
CUP_WALL = (CUP_OD - M_FD) / 2 - TOL       # TPU 杯壁厚 (沿用原圓杯: 1.6 mm)
_bmf = bmesh.new()
for (cx, cy, L, W) in M_FEET_S:
    bm_stadium(_bmf, cx, cy, L, W, Z_SEAT, M_Z0)
make_obj("Muse65_Feet", _bmf, "KBS_Keyboards", MAT["foot"], role="keyboard", kb="muse")

def tilt_objects(objs, M):
    for o in objs:
        o.matrix_world = M @ o.matrix_world


# 功能鍵盤 1x12 (先平放建模, 再以前下緣為軸抬成 6.5°)
bm = bmesh.new(); bm_box(bm, FX0, FX1, FY0, FY1L, FZ0, FZ0 + F_HC)
fn_case = make_obj("FnBar_Case", bm, "KBS_Keyboards", MAT["fn_case"], role="keyboard", kb="fn")
bv = fn_case.modifiers.new("bevel", 'BEVEL'); bv.width = 1.5; bv.segments = 3
pitch = F_W / 12
bm = bmesh.new()
for i in range(12):
    cx = FX0 + pitch * (i + 0.5)
    bm_box(bm, cx - 9, cx + 9, FYCL - 9, FYCL + 9, FZ0 + F_HC + 2.0, FZ0 + F_HT)
fn_caps = make_obj("FnBar_Keycaps_F1-F12", bm, "KBS_Keyboards", MAT["muse_cap"], role="keyboard", kb="fn")
tilt_objects([fn_case, fn_caps], M_F)

# F20 數字鍵盤 (原生前 15 / 後 27; 先以原生姿態建模, 再以前下緣為軸補轉 N_DELTA)
def f20_top_local(y):
    return N_Z0 + N_HF + (N_HB - N_HF) * y / N_D


_nx1 = N_X0 + N_W
_f20_sub = [  # 前下倒角, 後下倒角, 左右側面凹槽 (深 1 mm)
    ("yslab", N_X0 - 1, _nx1 + 1, -1, N_CHF[0], N_Z0 - 1, N_Z0 - 1, N_Z0 + N_CHF[1] * (1 + 1 / N_CHF[0]), N_Z0),
    ("yslab", N_X0 - 1, _nx1 + 1, N_D - N_CHR[0], N_D + 1, N_Z0 - 1, N_Z0 - 1, N_Z0, N_Z0 + N_CHR[1] * (1 + 1 / N_CHR[0])),
    ("box", N_X0 - 1, N_X0 + 1, N_ARCH[0], N_ARCH[1], N_Z0 + 1, N_Z0 + N_ARCH[2]),
    ("box", _nx1 - 1, _nx1 + 1, N_ARCH[0], N_ARCH[1], N_Z0 + 1, N_Z0 + N_ARCH[2]),
]
f20_objs = [solid("F20_Case", [("yslab", N_X0, _nx1, 0, N_D, N_Z0, N_Z0, N_Z0 + N_HF, N_Z0 + N_HB)], _f20_sub,
                  "KBS_Keyboards", MAT["f20_case"], role="keyboard", kb="f20")]
nmx = (N_W - 4 * U) / 2
nmy = (N_D - 6 * U) / 2
# 由前 (r=0) 到後: 0(2u) . Enter(直2u) / 1 2 3 / 4 5 6 +(直2u) / 7 8 9 / Num / * - / Esc ▤ Back(2u)
_nk = [[(0, 2, False), (2, 1, False), (3, 1, True, 2)],
       [(0, 1, False), (1, 1, False), (2, 1, False)],
       [(0, 1, False), (1, 1, False), (2, 1, False), (3, 1, True, 2)],
       [(0, 1, False), (1, 1, False), (2, 1, False)],
       [(0, 1, True), (1, 1, True), (2, 1, True), (3, 1, True)],
       [(0, 1, True), (1, 1, True), (2, 2, True)]]
nrows = [(nmy + (r + 0.5) * U, keys) for r, keys in enumerate(_nk)]
f20_objs.append(keycaps("F20_Keycaps", nrows, N_X0 + nmx, 0, f20_top_local, N_NAT, 3.0, N_CAP,
                        MAT["muse_cap"], "f20", MAT["muse_cap2"]))
f20_objs.append(bpy.data.objects["F20_Keycaps_Accent"])
N_FEET_L = [(N_X0 + N_FI, N_FI), (N_X0 + N_W - N_FI, N_FI), (N_X0 + N_FI, N_D - N_FI), (N_X0 + N_W - N_FI, N_D - N_FI)]
f20_objs.append(feet("F20_Feet", N_FEET_L, N_FD, N_Z0 - N_FH, N_Z0, "f20"))
tilt_objects(f20_objs, M_N)
# 傾斜後各腳墊底面中心的世界座標, 以及最低點 (TPU 杯底高度)
N_FEET = []
N_FOOT_LOW = []
for (x, y) in N_FEET_L:
    w = M_N @ Vector((x, y, N_Z0 - N_FH))
    N_FEET.append((w.x, w.y))
    N_FOOT_LOW.append(w.z - N_FD / 2 * SIN_D)


def f20_bottom_true(y):
    """F20 外殼底面含前後下倒角 (世界座標近似, 用於掃掠與收納座檢查)"""
    z = f20_bottom(y)
    if y < N_CHF[0]:
        z += N_CHF[1] * (N_CHF[0] - y) / N_CHF[0]
    if y > N_D - N_CHR[0]:
        z += N_CHR[1] * (y - (N_D - N_CHR[0])) / N_CHR[0]
    return z


def f20_bottom(y):
    """F20 外殼底面 (世界座標, 未扣倒角 → 偏保守)"""
    return N_Z0 + y * TAN_D


# ------------------------------------------------------------------ 骨架 (PETG)
POCK_R = CUP_OD / 2 + TOL
CO = TOL + TPU + CLIP_T          # 限位扣外緣距外殼

LEFT_ARM_X = 55.0
CENTER_X = M_USBX                 # 中梁與 Muse65 USB 同線, 兼作 Muse 導線槽支撐
RIGHT_ARM_X = 272.0
N_BEAM_X = prm("f20_beam_x", N_X0 + 40.0, "DESIGN", "F20 縱梁 / 腳架位置 (維持使用者指定的紅框位置)")
N_CAB_X = N_X0 + N_USBX            # F20 USB 出線位置 (後側靠左)
REAR_Y0, REAR_Y1 = 90.0, 108.0
FRONT_Y0, FRONT_Y1 = 8.0, 26.0
RISER_Y0, RISER_Y1 = M_BACK + TOL + TPU, FY1 + CO   # 支撐骨架前面兼作 Muse65 後側限位 (貼內縮的下殼, 伸入上框下方)
MX0 = M_STEP - CO                                  # Muse 側限位扣外緣 (下殼內縮後)
FN_CAB_X = FX1 + FN_P90_EXIT                      # 功能列 90° 插頭出線位置
PAD_COLS = prm("anti_slip_pad_columns_x", [12.0, 155.0, 272.0, 385.0], "DESIGN", "止滑墊直列 X 位置 (各排對齊)")
PAD_PTS = ([(x, 17.0) for x in PAD_COLS] +                                   # 前梁
           [(x, 99.0) for x in PAD_COLS] +                                   # 後梁
           [(PAD_COLS[0], RISER_Y1 - BW / 2), (PAD_COLS[2], RISER_Y1 - BW / 2), (PAD_COLS[3], RISER_Y1 - BW / 2)])  # 後方支撐梁 (X 155 處無梁)
KICK_X = [LEFT_ARM_X, N_BEAM_X]
X_RIGHT_END = N_X0 + N_W

def lbeam(xc, y0, y1):
    return ("box", xc - LW / 2, xc + LW / 2, y0, y1, 0, BT)

# 左骨架
L_add = [
    ("box", 0, SPLIT_X, FRONT_Y0, FRONT_Y1, 0, BT), ("box", 0, SPLIT_X, REAR_Y0, REAR_Y1, 0, BT),
    lbeam(LEFT_ARM_X, FRONT_Y0, RISER_Y1), lbeam(CENTER_X, FRONT_Y0, REAR_Y1),
    ("box", MX0, LEFT_ARM_X, RISER_Y1 - BW, RISER_Y1, 0, BT), lbeam(MX0 + LW / 2, REAR_Y0, RISER_Y1),   # 左上蓋支撐
]
# 右骨架
R_add = [
    ("box", SPLIT_X + JGAP, X_RIGHT_END + CO, FRONT_Y0, FRONT_Y1, 0, BT), ("box", SPLIT_X + JGAP, X_RIGHT_END + CO, REAR_Y0, REAR_Y1, 0, BT),
    lbeam(RIGHT_ARM_X, FRONT_Y0, RISER_Y1), lbeam(N_BEAM_X, FRONT_Y0, RISER_Y1),
    ("box", RIGHT_ARM_X, X_RIGHT_END + CO, RISER_Y1 - BW, RISER_Y1, 0, BT),   # 右上蓋支撐
]
L_sub, R_sub = [], []
# 上蓋磁鐵 (v1.10.1): 磁鐵埋在上蓋裙邊底部的小墊塊裡 (裙邊內側, 不外露);
# 骨架梁上的磁鐵故意凸出 0.9 mm, 卡進墊塊底部的淺凹孔 = 定位, 不需定位柱或凸台。
CVM = prm("top_cover_magnet", {"magnet_d": 5.0, "magnet_h": 2.0, "pocket_d": 5.2, "pocket_h": 2.1,
          "frame_pocket_h": 1.1, "recess_d": 5.6, "recess_h": 1.0, "inset": 3.6,
          "foot_len": 8.0, "foot_depth": 7.5, "foot_h": 5.0}, "DESIGN",
          "骨架磁鐵凸出梁頂 0.9 mm 兼定位 (凹孔每邊 0.3 間隙); 兩磁鐵面間隙約 0.2 mm; 上蓋重量由裙邊承受")
# (類型, 沿裙邊位置): L=左裙邊(沿 Y) / B=後裙邊(沿 X) / R=右裙邊(沿 Y)
CV_FEET = prm("top_cover_magnet_feet", [("L", 120.0), ("B", 20.0), ("B", 336.2), ("R", 132.0)], "DESIGN",
              "左蓋: 左裙邊 Y120、後裙邊 X20 (骨架磁鐵讓出左腳架插銷路徑 Y≈134–139); "
              "右蓋: 後裙邊 X336.2 (F20 線材缺口與右腳架收納座之間)、右裙邊 Y132 (下方有後梁)")


def cv_foot(kind, a):
    """回傳 (墊塊 box, 磁鐵中心 x, y)"""
    m = CVM
    hl, d, z0, z1 = m["foot_len"] / 2, m["foot_depth"], BT, BT + m["foot_h"]
    if kind == "L":
        return ("box", MX0, MX0 + d, a - hl, a + hl, z0, z1), MX0 + m["inset"], a
    if kind == "R":
        xe = X_RIGHT_END + CO
        return ("box", xe - d, xe, a - hl, a + hl, z0, z1), xe - m["inset"], a
    return ("box", a - hl, a + hl, RISER_Y1 - d, RISER_Y1, z0, z1), a, RISER_Y1 - m["inset"]


for kind, a in CV_FEET:
    _, mx, my = cv_foot(kind, a)
    ts = L_sub if mx < SPLIT_X else R_sub
    ts.append(("cyl", mx, my, CVM["pocket_d"] / 2, BT - CVM["frame_pocket_h"], BT + 1))   # 骨架磁鐵槽 (磁鐵凸出 0.9)
# 腳墊凹槽
CUP_GROW = TOL + CUP_WALL                 # 杯外形 = 腳墊 + 每邊 (間隙 + 杯壁)
for (x, y, L, W) in M_FEET_S:
    ta, ts = (L_add, L_sub) if x < SPLIT_X else (R_add, R_sub)
    pl, pw = L + 2 * (CUP_GROW + TOL), W + 2 * (CUP_GROW + TOL)
    if y < FRONT_Y0:   # 前腳墊落在前梁之前: 前梁往前長出承托耳片
        ta.append(("box", x - pl / 2 - 2.5, x + pl / 2 + 2.5, y - pw / 2 - 2.5, FRONT_Y0 + 1, 0, BT))
    ts.append(("stadium", x, y, pl, pw, BT - POCKET, BT + 1))
# F20 腳墊座: 原生約 5.8°, 骨架只補差額; 每顆腳墊杯底 = 該腳墊最低點
N_BOSS = []
for (x, y), zlow in zip(N_FEET, N_FOOT_LOW):
    cup_bottom = zlow - TPU
    boss_top = max(BT, cup_bottom + POCKET)
    N_BOSS.append(round(boss_top - BT, 2))
    R_add.append(("cyl", x, y, POCK_R + 2, 0.02, boss_top))   # 腳墊座 (底面略高 0.02 避免與梁底共面): 由骨架底面起, 不論是否落在梁上都有承托
    R_sub.append(("cyl", x, y, POCK_R, cup_bottom, boss_top + 1))
# 限位扣下方的梁端延伸 (扣件本體另件, 以燕尾+M3 固定於梁端)
CLIPS = []  # (name, kb, side, along_center, case_z0)
MUSE_FCLIP_X = prm("muse_front_clip_x", [M_FEET_S[0][0], M_FEET_S[1][0]], "DESIGN", "Muse65 前限位扣: 與前腳墊同 X (使用者指定綠框位置)")
F20_FCLIP_X = prm("f20_front_clip_x", [round(N_FEET[0][0], 2), round(N_FEET[1][0], 2)], "DESIGN", "F20 前限位扣左右各一, 與前腳墊同 X")
# Muse 左側前後各一: 後扣位於底部斜面區, 襯墊沿斜面上緣往上 CLIP_OVER (見下方限位扣迴圈)
CLIPS += [("Clip_Muse_L_Front", "muse", "-x", 17.0, M_Z0), ("Clip_Muse_L_Rear", "muse", "-x", 99.0, M_Z0),
          ("Clip_Muse_Front_L", "muse", "-y", MUSE_FCLIP_X[0], M_Z0), ("Clip_Muse_Front_R", "muse", "-y", MUSE_FCLIP_X[1], M_Z0),
          ("Clip_F20_R_Front", "f20", "+x", 17.0, f20_bottom(17.0)), ("Clip_F20_R_Rear", "f20", "+x", 103.0, f20_bottom(103.0)),
          ("Clip_F20_Front_L", "f20", "-y", F20_FCLIP_X[0], f20_bottom(0.0) + N_CHF[1]),   # 前面下緣有倒角: 襯墊貼倒角上方
          ("Clip_F20_Front_R", "f20", "-y", F20_FCLIP_X[1], f20_bottom(0.0) + N_CHF[1])]
for (nm, kb, side, a, z0) in CLIPS:
    if side == "-x":
        L_add.append(("box", MX0, M_STEP, a - CLIP_L / 2, a + CLIP_L / 2, 0, BT))
    elif side == "-y":   # 前扣下方承托耳片: 由前梁往前長出
        y_face = M_STEP if kb == "muse" else 0.0
        (L_add if a < SPLIT_X else R_add).append(("box", a - CLIP_L / 2, a + CLIP_L / 2, y_face - CO, FRONT_Y0 + 1, 0, BT))
# 功能鍵盤支撐塊 (riser)
# 頂面為 6.5° 斜面, 讓原生平的功能列與 Muse65 同角度
RZ1 = FZ0 - TPU                               # 前緣處支撐面高度 (最低)


def riser_top(y):
    return fn_bottom(y) - TPU


def slab_under_fn(x0, x1, y0, y1, dz_bot, dz_top, flat_bottom=None):
    zb0 = flat_bottom if flat_bottom is not None else fn_bottom(y0) + dz_bot
    zb1 = flat_bottom if flat_bottom is not None else fn_bottom(y1) + dz_bot
    return ("yslab", x0, x1, y0, y1, zb0, zb1, fn_bottom(y0) + dz_top, fn_bottom(y1) + dz_top)


for (rx0, rx1, lx0, lx1, tgt) in ((FX0 - CO, FX0 + 28, FX0 - CO, FX0 - TOL - TPU, L_add),
                                  (FX1 - 28, FX1 + CO, FX1 + TOL + TPU, FX1 + CO, R_add)):
    tgt.append(slab_under_fn(rx0, rx1, RISER_Y0, RISER_Y1, 0, -TPU, flat_bottom=BT - 0.01))      # 支撐骨架本體
    tgt.append(slab_under_fn(lx0, lx1, RISER_Y0, RISER_Y1, -TPU - 0.01, CLIP_OVER))             # 端面低位擋邊
    tgt.append(("box", rx0, rx1, FY1 + TOL + TPU, RISER_Y1, riser_top(FY0) - 0.01, fn_bottom(FY1) + CLIP_OVER))  # 後側擋邊
# 防滑墊凹槽 (骨架底面)
for (x, y) in PAD_PTS:
    (L_sub if x < SPLIT_X else R_sub).append(("cyl", x, y, PAD_D / 2 + 0.2, -1, 1.0))
# 可展開腳架收納座: 往上凸 (骨架底面保持全平, 可直接平放列印); 凹槽由底面開口, 腳架往下翻
KICK_HZ = prm("kickstand_hinge_z", 3.8, "DESIGN", "鉸鏈軸高度; 留空間給鉸鏈下後方的擋止凸耳")
POD_POCKET_TOP = KICK_HZ + max(KICK_T / 2, KICK_BARREL_R) + TOL
POD_TOP = prm("kickstand_pod_top_z", round(POD_POCKET_TOP + 1.5, 2), "DERIVED", "收納座頂面高度 (凹槽頂 + 1.5 mm 頂板)")
_TH = math.radians(180.0 - KICK_ANG)      # 展開轉角 (由收起位置繞鉸鏈轉 100°)
_SIN, _COS = math.sin(_TH), math.cos(_TH)
_HB = KICK_T / 2 + KICK_BOOT["flap"]     # 止滑條外緣到腳中心線
# 止滑條底面斜切補償: 展開後整面平貼桌面。
# 桌面在骨架座標中 = 通過前排止滑墊著地點 (Y 17, z -DESK) 、往後下降 ε = atan(lift / (HY - 17)) 的平面。
# 止滑條底面法向 (腳的區域座標, 相對鉸鏈) = R(-θ)·桌面法向; 最薄處 STRIP_MIN 厚。
STRIP_MIN = prm("kickstand_strip_min_thickness", 0.8, "DESIGN", "止滑條斜切後最薄處厚度")
_FPY = 17.0


def strip_plane(lift):
    """回傳 (ε, 區域法向 (ny, nz), 平面常數 d, PETG 腳本體長度, 止滑條最厚處)"""
    eps = math.atan(lift / (KICK_HY - _FPY))
    ny, nz = -math.sin(_TH + eps), -math.cos(_TH + eps)          # 區域座標中的底面外法向
    wy, wz = -math.sin(eps), -math.cos(eps)                      # 骨架座標中的桌面外法向 (朝下)
    d = wy * (_FPY - KICK_HY) + wz * (-DESK - KICK_HZ)           # 桌面平面 (相對鉸鏈)
    # 最薄角在 z = +h 側 (nz > 0): ny*(yt - STRIP_MIN) + nz*h = d
    yt = STRIP_MIN + (d - nz * _HB) / ny
    thick = STRIP_MIN + 2 * _HB * abs(nz / ny)
    return eps, (ny, nz), d, -yt, thick


SP1, SP2 = strip_plane(KICK_LIFT), strip_plane(KICK_LIFT2)
KICK_L = SP1[3] + SP1[4]      # 內腳含止滑條最長處
KICK_L2 = SP2[3] + SP2[4]     # 外框含止滑條最長處
KICK_SPUR_R = KICK_HZ - 0.2            # 擋止凸耳半徑 (收起時最低點仍高於骨架底面)
KICK_LEDGE_Y = KICK_BARREL_R + 0.2      # 擋止台階前緣 (相對鉸鏈, 往後)
KICK_LEG = SP1[3]     # 內腳 PETG 本體長度
KICK_LEG2 = SP2[3]    # 外框 PETG 本體長度
KICK_WI = KICK_W - 2 * KICK_RAIL - 2 * TOL   # 內腳寬 (夾在外框兩側邊之間)
assert KICK_LEG2 - KICK_XBAR >= KICK_L + 0.3, "內腳止滑條會碰到外框橫桿"
POCKET_Y0, POCKET_Y1 = KICK_HY - KICK_L2 - 0.5, KICK_HY + KICK_SPUR_R + 0.4
POD_Y0, POD_Y1 = POCKET_Y0 - 1.0, POCKET_Y1 + 1.2
assert POD_Y1 <= RISER_Y1 - 2.0 - 0.3, "收納座會碰到右上蓋後裙邊"
assert POD_Y0 >= N_D + 0.3 or POD_TOP <= f20_bottom_true(POD_Y0) - 1.0, "收納座碰到 F20 (含後下倒角)"
for x in KICK_X:
    tgt_a, tgt_s = (L_add, L_sub) if x < SPLIT_X else (R_add, R_sub)
    tgt_a.append(("box", x - KICK_W / 2 - 3, x + KICK_W / 2 + 3, POD_Y0, POD_Y1, 0, POD_TOP))
    # 凹槽由底面開口; 鉸鏈後方上半留擋止台階 (底面 = 鉸鏈軸高 + 0.05), 凸耳轉到 θ 時平面頂住台階底
    _px = (x - KICK_W / 2 - TOL, x + KICK_W / 2 + TOL)
    tgt_s.append(("box", *_px, POCKET_Y0, KICK_HY + KICK_LEDGE_Y, -1, POD_POCKET_TOP))
    tgt_s.append(("box", *_px, KICK_HY + KICK_LEDGE_Y - 0.01, POCKET_Y1, -1, KICK_HZ + 0.05))
    # 卡點凹坑 (側壁內面): 收起位置 / 展開 θ 位置 (凸點在腳中心線上, 距鉸鏈 off, 朝尖端)
    _d = KICK_DETENT
    for (dy, dz) in ((-_d["off"], 0.0), (-_d["off"] * _COS, -_d["off"] * _SIN)):
        for sx in (-1, 1):
            xa = x + sx * (KICK_W / 2 + TOL - 0.1)
            xb = x + sx * (KICK_W / 2 + _d["bump_h"] + 0.15)
            tgt_s.append(("xcyl", KICK_HY + dy, KICK_HZ + dz, _d["dimple_r"], min(xa, xb), max(xa, xb)))
    tgt_s.append(("xcyl", KICK_HY, KICK_HZ, KICK_PIN / 2 + 0.1, x - KICK_W / 2 - 3.5, x + KICK_W / 2 + 3.5))
    # 插銷由 -X 側插入: 若收納座 -X 側壁埋在 F1–F12 支撐骨架裡, 開一條通道讓插銷 (含圓帽) 能從支撐骨架左端插進來
    _ph = KICK_PIN_HW
    if FX0 - CO < x - KICK_W / 2 - 3 < FX0 + 28:
        tgt_s.append(("xcyl", KICK_HY, KICK_HZ, _ph["head_r"] + 0.3, FX0 - CO - 1, x - KICK_W / 2 - 3))
    else:   # 圓帽在收納座外側的讓位 (下方支撐梁頂面挖淺槽)
        tgt_s.append(("xcyl", KICK_HY, KICK_HZ, _ph["head_r"] + 0.3, x - KICK_W / 2 - 3 - _ph["head_t"] - 0.5, x - KICK_W / 2 - 3))
    tgt_s.append(("xcyl", KICK_HY, KICK_HZ, _ph["lip_r"] + 0.3, x + KICK_W / 2 + 3, x + KICK_W / 2 + 3 + _ph["lip_t"] + 1.0))
# F1–F12 支撐塊改為鏤空骨架: 側面與前後開窗, 只留頂板、底部橫桿與四角立柱
for (rx0, rx1, sub) in ((FX0 - CO, FX0 + 28, L_sub), (FX1 - 28, FX1 + CO, R_sub)):
    wz0, wz1 = BT + RISER_RIM_BOTTOM, riser_top(RISER_Y0) - RISER_RIM
    sub.append(("box", rx0 - 1, rx1 + 1, RISER_Y0 + RISER_RIM, RISER_Y1 - RISER_RIM, wz0, wz1))   # 左右貫穿窗
    sub.append(("box", rx0 + RISER_RIM, rx1 - RISER_RIM, RISER_Y0 - 1, RISER_Y1 + 1, wz0, wz1))   # 前後貫穿窗
# 分段接合: 對接處上下挖凹槽放夾扣板, 並開卡扣銷孔
JOINT_YC = [("Front", (FRONT_Y0 + FRONT_Y1) / 2), ("Rear", (REAR_Y0 + REAR_Y1) / 2)]
JX = SPLIT_X + JGAP / 2
JPINS = [(sx * JC["pin_dx"], sy * JC["pin_dy"]) for sx in (-1, 1) for sy in (-1, 1)]
for _, yc in JOINT_YC:
    hx, hy = JC["L"] / 2 + TOL, JC["W"] / 2 + TOL
    for sub in (L_sub, R_sub):
        sub.append(("box", JX - hx, JX + hx, yc - hy, yc + hy, BT - JC["recess"], BT + 1))   # 上凹槽
        sub.append(("box", JX - hx, JX + hx, yc - hy, yc + hy, -1, JC["recess"]))            # 下凹槽
        for (dx, dy) in JPINS:
            sub.append(("cyl", JX + dx, yc + dy, JC["pin_d"] / 2 + 0.2, -1, BT + 1))

def clip_geom(kb, side, a, z0):
    """限位扣: 回傳 (扣牆, TPU 內襯) 基本形; 扣牆底面略低於骨架頂面, 與骨架聯集成一體"""
    zt = z0 + CLIP_OVER
    zb = BT - 0.01
    if kb == "muse":
        x0, x1, y0, y1 = M_STEP, M_W - M_STEP, M_STEP, M_BACK   # 貼內縮的下殼表面
    else:
        x0, x1, y0, y1 = N_X0, N_X0 + N_W, 0, N_D
    h = CLIP_L / 2
    if side == "-x" and kb == "muse":
        # 下殼側面下緣沿底部斜面變化: 襯墊與扣牆頂面跟著斜面上緣走, 只接觸側面最下方 CLIP_OVER
        ya, yb = a - h, a + h
        za, zbb = muse_relief_z(ya), muse_relief_z(yb)
        w = ("yslab", x0 - CO, x0 - TOL - TPU, ya, yb, zb, zb, za + CLIP_OVER, zbb + CLIP_OVER)
        l = ("yslab", x0 - TOL - TPU, x0 - TOL, ya, yb, za, zbb, za + CLIP_OVER, zbb + CLIP_OVER)
    elif side == "-x":
        w = ("box", x0 - CO, x0 - TOL - TPU, a - h, a + h, zb, zt); l = ("box", x0 - TOL - TPU, x0 - TOL, a - h, a + h, z0, zt)
    elif side == "+x":
        w = ("box", x1 + TOL + TPU, x1 + CO, a - h, a + h, zb, zt); l = ("box", x1 + TOL, x1 + TOL + TPU, a - h, a + h, z0, zt)
    elif side == "-y":
        w = ("box", a - h, a + h, y0 - CO, y0 - TOL - TPU, zb, zt); l = ("box", a - h, a + h, y0 - TOL - TPU, y0 - TOL, z0, zt)
    else:
        w = ("box", a - h, a + h, y1 + TOL + TPU, y1 + CO, zb, zt); l = ("box", a - h, a + h, y1 + TOL, y1 + TOL + TPU, z0, zt)
    return w, l


# 扣牆併入骨架 (一體列印)
for (nm, kb, side, a, z0) in CLIPS:
    w, _l = clip_geom(kb, side, a, z0)
    wx = (w[1] + w[2]) / 2
    (L_add if wx < SPLIT_X else R_add).append(w)

solid("Frame_Left_PETG", L_add, L_sub, "KBS_Skeleton_PETG", MAT["petg"], role="printed", material="PETG", part="Frame_Left")
solid("Frame_Right_PETG", R_add, R_sub, "KBS_Skeleton_PETG", MAT["petg"], role="printed", material="PETG", part="Frame_Right")

# 上下夾扣件 (PETG): 下板 + 4 支開口卡扣銷 / 上板 + 沉孔; 銷頭卡在上板沉孔內, 與上板頂面齊平
JZ_B0, JZ_B1 = JC["recess"] - JC["plate"], JC["recess"]                 # 下板 (凸出骨架底面 0.5)
JZ_T0, JZ_T1 = BT - JC["recess"], BT - JC["recess"] + JC["plate"]       # 上板 (凸出骨架頂面 0.5)
for nm, yc in JOINT_YC:
    hx, hy = JC["L"] / 2, JC["W"] / 2
    adds = [("box", JX - hx, JX + hx, yc - hy, yc + hy, JZ_B0, JZ_B1)]
    subs = []
    for (dx, dy) in JPINS:
        px, py = JX + dx, yc + dy
        adds.append(("cyl", px, py, JC["pin_d"] / 2, JZ_B1 - 0.01, JZ_T1 - JC["lip_h"] + 0.1))  # 銷身
        adds.append(("cyl", px, py, JC["lip_d"] / 2, JZ_T1 - JC["lip_h"] + 0.05, JZ_T1))       # 銷頭倒鉤 (離沉孔底 0.05)
        subs.append(("box", px - JC["slot"] / 2, px + JC["slot"] / 2, py - JC["lip_d"], py + JC["lip_d"], JZ_T0 - 0.5, JZ_T1 + 1))  # 開口讓銷頭可捏合
    solid(f"JointClamp_{nm}_Bottom_PETG", adds, subs, "KBS_Skeleton_PETG", MAT["petg"], role="printed", material="PETG",
          part="JointClamp_Bottom")
    tsubs = []
    for (dx, dy) in JPINS:
        px, py = JX + dx, yc + dy
        tsubs.append(("cyl", px, py, JC["pin_d"] / 2 + 0.1, JZ_T0 - 1, JZ_T1 + 1))
        tsubs.append(("cyl", px, py, JC["lip_d"] / 2 + 0.15, JZ_T1 - JC["lip_h"], JZ_T1 + 1))   # 沉孔: 銷頭卡在這
    solid(f"JointClamp_{nm}_Top_PETG", [("box", JX - hx, JX + hx, yc - hy, yc + hy, JZ_T0, JZ_T1)], tsubs,
          "KBS_Skeleton_PETG", MAT["petg"], role="printed", material="PETG", part="JointClamp_Top")

# 限位扣 TPU 內襯 (扣牆已併入骨架一體列印)
for (nm, kb, side, a, z0) in CLIPS:
    _w, l = clip_geom(kb, side, a, z0)
    solid(nm + "_Liner_TPU", [l], [], "KBS_Soft_TPU", MAT["tpu"], role="printed", material="TPU95A", part="Clip_Liner")

# TPU 腳墊杯 (放入凹槽, 不黏貼)
for i, (x, y, L, W) in enumerate(M_FEET_S):
    zf = BT - POCKET
    solid(f"FootCup_Muse_{i + 1}_TPU",
          [("stadium", x, y, L + 2 * CUP_GROW, W + 2 * CUP_GROW, zf, zf + CUP_H)],
          [("stadium", x, y, L + 2 * TOL, W + 2 * TOL, zf + TPU, zf + CUP_H + 1)],
          "KBS_Soft_TPU", MAT["tpu"], role="printed", material="TPU95A", part="FootCup_Muse_Stadium")
for i, (x, y) in enumerate(N_FEET):
    zf = N_FOOT_LOW[i] - TPU
    # F20 傾斜 6.5°: 杯緣高度取到「外殼底面在杯緣前端的高度 - 0.3」, 避免碰到外殼
    case_bottom_at_rim = f20_bottom(y - CUP_OD / 2) if y - CUP_OD / 2 > 0 else f20_bottom(0)
    ch = min(CUP_H, case_bottom_at_rim - 0.3 - zf)
    solid(f"FootCup_F20_{i + 1}_TPU",
          [("cyl", x, y, CUP_OD / 2, zf, zf + ch)],
          [("cyl", x, y, N_FD / 2 + TOL, zf + TPU, zf + ch + 1)],
          "KBS_Soft_TPU", MAT["tpu"], role="printed", material="TPU95A", part="FootCup")
# Muse 後限位: 下殼後表面下緣已被底部斜面抬高 → 襯墊改貼在斜面上緣以上 CLIP_OVER 範圍, 由支撐骨架前框頂梁頂住
STOP_Z0 = max(muse_relief_z(M_BACK) + 0.3, riser_top(RISER_Y0) - RISER_RIM)
STOP_Z1 = STOP_Z0 + CLIP_OVER
assert STOP_Z1 <= riser_top(RISER_Y0) and STOP_Z1 < muse_band_bottom(M_BACK) - 1, "後限位襯墊沒有骨架頂梁可靠"
# 功能鍵盤 TPU 承托墊與側襯
for nm, xa, xb, lip_side in (("L", FX0, FX0 + 28, "-x"), ("R", FX1 - 28, FX1, "+x")):
    solid(f"FnPad_{nm}_TPU", [slab_under_fn(xa, xb, max(FY0, RISER_Y0), FY1, -TPU, 0)], [], "KBS_Soft_TPU", MAT["tpu"],
          role="printed", material="TPU95A", part="FnPad")
    rxa, rxb = (FX0 - CO, FX0 + 28) if nm == "L" else (FX1 - 28, FX1 + CO)
    solid(f"MuseRearStop_{nm}_TPU", [("box", rxa, rxb, M_BACK + TOL, M_BACK + TOL + TPU, STOP_Z0, STOP_Z1)], [], "KBS_Soft_TPU",
          MAT["tpu"], role="printed", material="TPU95A", part="MuseRearStop")
    solid(f"FnLiner_{nm}_Rear_TPU", [("box", xa, xb, FY1 + TOL, FY1 + TOL + TPU, fn_bottom(FY1), fn_bottom(FY1) + CLIP_OVER)], [], "KBS_Soft_TPU",
          MAT["tpu"], role="printed", material="TPU95A", part="FnLiner")
    if lip_side == "-x":
        solid("FnLiner_L_End_TPU", [slab_under_fn(FX0 - TOL - TPU, FX0 - TOL, FY0, FY1, 0, CLIP_OVER)], [], "KBS_Soft_TPU",
              MAT["tpu"], role="printed", material="TPU95A", part="FnLiner_End")
    else:
        solid("FnLiner_R_End_TPU", [slab_under_fn(FX1 + TOL, FX1 + TOL + TPU, FY0, FY1, 0, CLIP_OVER)], [], "KBS_Soft_TPU",
              MAT["tpu"], role="printed", material="TPU95A", part="FnLiner_End")

# ------------------------------------------------------------------ 線材管理
# 依使用者要求, 不設線槽與集線器; 線材自然往後延伸 (只保留 USB 禁區檢查)
MUSE_PLUG_END_Y = M_BACK + PST[0] + PST[1]     # Muse 直插插頭 + 應力消除段末端 (在功能列下方)

# 公差測試件: 一段梁 + 腳墊凹槽 + 限位扣端
solid("TestCoupon_Tolerance_PETG",
      [("box", 0, 40, 0, 24, 0, BT), ("box", -CO, 0, 6, 18, 0, BT)],
      [("cyl", 20, 12, POCK_R, BT - POCKET, BT + 1)], "KBS_Skeleton_PETG", MAT["petg"],
      role="coupon", material="PETG", part="TestCoupon")
bpy.data.objects["TestCoupon_Tolerance_PETG"].location = (-80, -80, 0)

# ------------------------------------------------------------------ 俯視補齊: 左右上蓋 + 櫻花徽章
# 上蓋頂面與功能列外殼頂面齊平, 讓俯視外形補成完整矩形; 同時遮住插頭與線材。
# 上蓋為薄殼 (頂板 + 外側裙邊), 立在支撐梁上, 可直接往上取下。
CV_T = prm("top_cover_thickness", 2.0, "DESIGN")
prm("top_cover_top", "與功能列外殼頂面同一 6.5° 斜面", "DERIVED")
FN_NOTCH_EXTRA = prm("fn_cable_notch_extra_clearance", 6.0, "DESIGN", "右上蓋後裙邊藍線缺口往 +X 加寬, 讓裙邊遠離線材")
CV_Y0 = M_D + TOL
CV_Y1 = RISER_Y1
LCV_X1 = FX0 - 0.5                      # 左上蓋頂板右緣 (與功能列留 0.5 mm)
LCV_SK_X1 = FX0 - CO - TOL              # 裙邊避開左支撐骨架
RCV_X0 = FX1 + 0.5
RCV_SK_X0 = FX1 + CO + TOL


def cz(y):
    """上蓋頂面: 與功能列外殼頂面同一斜面"""
    return fn_plane(y, F_HC)


def cover_slab(x0, x1, y0, y1, bottom=None):
    """bottom=None: 頂板 (厚 CV_T); 否則為由 bottom 立起的裙邊"""
    if bottom is None:
        return ("yslab", x0, x1, y0, y1, cz(y0) - CV_T, cz(y1) - CV_T, cz(y0), cz(y1))
    # 裙邊頂端埋入頂板一半厚度, 避免與頂板共面 (布林運算才會乾淨)
    return ("yslab", x0, x1, y0, y1, bottom, bottom, cz(y0) - CV_T / 2, cz(y1) - CV_T / 2)


# USB 禁區 (平放座標) — 之後隨鍵盤一起傾斜; 這裡先算出世界座標範圍給上蓋開缺口
KO_FN_L = (FX1 + 0.05, FX1 + P90[1] + INS, FYCL - P90[0] / 2 - 1, FYCL + P90[0] / 2 + 10 + 1,
           FZ0 + F_USBZ - P90[2] / 2 - 1, FZ0 + F_USBZ + P90[2] / 2 + 1)
KO_N_L = (N_CAB_X - PST_WH[0] / 2 - 1, N_CAB_X + PST_WH[0] / 2 + 1, N_D + 0.05, N_D + PST[0] + PST[1] + INS,
          N_Z0 + N_USBZ - PST_WH[1] / 2 - 1, N_Z0 + N_USBZ + PST_WH[1] / 2 + 1)


def box_world_zmax(b, M):
    return max((M @ Vector((x, y, z))).z for x in b[0:2] for y in b[2:4] for z in b[4:6])


def cover_posts(side):
    """上蓋裙邊磁鐵墊塊: 底面與裙邊同高 (坐在梁上); 底部淺凹孔容納骨架凸出的磁鐵, 上方為上蓋磁鐵槽"""
    adds, subs = [], []
    for kind, a in CV_FEET:
        blk, mx, my = cv_foot(kind, a)
        if (mx < SPLIT_X) != (side == "L"):
            continue
        adds.append(blk)
        z_r = BT + CVM["recess_h"]
        subs.append(("cyl", mx, my, CVM["recess_d"] / 2, BT - 1, z_r))
        subs.append(("cyl", mx, my, CVM["pocket_d"] / 2, z_r - 0.05, z_r + CVM["pocket_h"]))
    return adds, subs


_cpl, _cpl_s = cover_posts("L")
_cpr, _cpr_s = cover_posts("R")
# 上蓋頂面為無圖案平面 (使用者要求移除櫻花鑲片)
solid("TopCover_Left_PETG",
      [cover_slab(MX0, LCV_X1, CV_Y0, CV_Y1),
       cover_slab(MX0, MX0 + CV_T, CV_Y0, CV_Y1, BT),
       cover_slab(MX0, LCV_SK_X1, CV_Y1 - CV_T, CV_Y1, BT)] + _cpl,
      _cpl_s, "KBS_Skeleton_PETG", MAT["petg_pink"], role="printed", material="PETG", part="TopCover_Left")
solid("TopCover_Right_PETG",
      [cover_slab(RCV_X0, X_RIGHT_END + CO, CV_Y0, CV_Y1),
       cover_slab(X_RIGHT_END + CO - CV_T, X_RIGHT_END + CO, N_D + TOL, CV_Y1, BT),
       cover_slab(RCV_SK_X0, X_RIGHT_END + CO, CV_Y1 - CV_T, CV_Y1, BT)] + _cpr,
      [("box", M_W + GAP / 2, X_RIGHT_END + CO + 1, CV_Y0 - 1, N_D + TOL, -10, 100),   # 讓出 F20 上方 (L 形)
       # 後裙邊線材缺口 (由下往上開, 上蓋可直接取下)
       ("box", RCV_SK_X0 - 1, FX1 + P90[1] + INS + 1 + FN_NOTCH_EXTRA, CV_Y1 - CV_T - 1, CV_Y1 + 1, BT - 1,
        box_world_zmax(KO_FN_L, M_F) + 1.5),
       ("box", N_CAB_X - PST_WH[0] / 2 - 2, N_CAB_X + PST_WH[0] / 2 + 2, CV_Y1 - CV_T - 1, CV_Y1 + 1, BT - 1,
        box_world_zmax(KO_N_L, M_N) + 1.5)] + _cpr_s,
      "KBS_Skeleton_PETG", MAT["petg_pink"], role="printed", material="PETG", part="TopCover_Right")

# TPU 防滑墊 (嵌入骨架底面凹槽)
for i, (x, y) in enumerate(PAD_PTS):
    solid(f"AntiSlipPad_{i + 1}_TPU", [("cyl", x, y, PAD_D / 2, -DESK, 1.0)], [], "KBS_Soft_TPU", MAT["tpu"],
          role="printed", material="TPU95A", part="AntiSlipPad")

# 可展開腳架 (原點 = 鉸鏈軸; rotation X = -90° 為展開)
# 兩段式巢狀腳架 (樣式參考使用者鍵盤): U 形外框腳 (第二段, 較長) 內套實心內腳 (第一段, 較短), 共用一根鉸鏈銷, 各自翻開
def _xbumps(cx, half_w, dy, dz, hz, d):
    """兩側面朝外的卡點凸點 (沿 X 的短圓柱)"""
    return [("xcyl", KICK_HY + dy, hz + dz, d["bump_r"], cx + sx * half_w - (0.01 if sx > 0 else d["bump_h"]),
             cx + sx * half_w + (d["bump_h"] if sx > 0 else 0.01)) for sx in (-1, 1)]


def _xdimples(cx, face_half, dy, dz, hz, d):
    """從某個朝內的側面挖入的卡點凹坑"""
    out = []
    for sx in (-1, 1):
        xa = cx + sx * (face_half - 0.1)
        xb = cx + sx * (face_half - TOL + d["bump_h"] + 0.15)
        out.append(("xcyl", KICK_HY + dy, hz + dz, d["dimple_r"], min(xa, xb), max(xa, xb)))
    return out


for i, x in enumerate(KICK_X):
    hz = KICK_HZ
    _d = KICK_DETENT
    side = 'L' if i == 0 else 'R'
    pin = ("xcyl", KICK_HY, hz, KICK_PIN / 2 + 0.15, x - KICK_W / 2 - 1, x + KICK_W / 2 + 1)
    zt0, zt1 = hz - KICK_T / 2, hz + KICK_T / 2
    # U 形外框 (第二段): 鉸鏈在後 (Y = HY), 尖端朝前 (-Y); 鉸鏈後方有凸輪, 展開到 θ 時頂住凹槽頂
    yo = KICK_HY - KICK_LEG2
    wo = KICK_W / 2
    # 擋止凸耳 (YZ 扇形, 收起時位於鉸鏈下後方 -θ-25° ~ -θ; 轉到 θ 時前緣變水平, 頂住台階)
    a1 = -_TH
    a0 = a1 - math.radians(25)
    spur_pts = ([(KICK_HY + 1.0 * math.cos(a0 + (a1 - a0) * k / 8), hz + 1.0 * math.sin(a0 + (a1 - a0) * k / 8)) for k in range(9)] +
                [(KICK_HY + KICK_SPUR_R * math.cos(a1 - (a1 - a0) * k / 8), hz + KICK_SPUR_R * math.sin(a1 - (a1 - a0) * k / 8)) for k in range(9)])
    outer_add = [("box", x - wo, x - wo + KICK_RAIL, yo, KICK_HY + 0.5, zt0, zt1),     # 板身伸進鉸鏈筒內 0.5 (避免端面剛好切過軸心)
                 ("box", x + wo - KICK_RAIL, x + wo, yo, KICK_HY + 0.5, zt0, zt1),
                 ("box", x - wo, x + wo, yo, yo + KICK_XBAR, zt0, zt1),
                 ("xcyl", KICK_HY, hz, KICK_BARREL_R, x - wo, x - wo + KICK_RAIL),
                 ("xcyl", KICK_HY, hz, KICK_BARREL_R, x + wo - KICK_RAIL, x + wo),
                 ("xprism", spur_pts, x - wo, x - wo + KICK_RAIL), ("xprism", spur_pts, x + wo - KICK_RAIL, x + wo)] \
        + _xbumps(x, wo, -_d["off"], 0.0, hz, _d)
    # 外框側邊內面的凹坑 (內腳卡點, 見下)
    outer_sub = [pin]
    # 內腳卡點: 只在「兩支都收起」位置 (半徑 inner_off, 在板身區); 內腳或外框一轉開就脫離
    for (dy, dz) in ((-_d["inner_off"], 0.0),):
        outer_sub += _xdimples(x, KICK_WI / 2 + TOL, dy, dz, hz, _d)
    outer = solid(f"KickstandOuter_{side}_PETG", outer_add, outer_sub, "KBS_Skeleton_PETG", MAT["petg"],
                  role="printed", material="PETG", part="KickstandOuter", kickstand=True, stage=2)
    # 實心內腳 (第一段)
    yi = KICK_HY - KICK_LEG
    wi = KICK_WI / 2
    inner = solid(f"KickstandInner_{side}_PETG",
                  [("box", x - wi, x + wi, yi, KICK_HY + 0.5, zt0, zt1), ("xcyl", KICK_HY, hz, KICK_BARREL_R, x - wi, x + wi),
                   ("xprism", spur_pts, x - wi, x + wi)]
                  + _xbumps(x, wi, -_d["inner_off"], 0.0, hz, _d),
                  [pin], "KBS_Skeleton_PETG", MAT["petg"], role="printed", material="PETG", part="KickstandInner",
                  kickstand=True, stage=1)
    # 米色 TPU 止滑條 (U 形包住尖端)
    b = KICK_BOOT
    strips = []
    for nm, hw, ytip, ln, stage, sp in (("Outer", wo, yo, KICK_XBAR, 2, SP2), ("Inner", wi, yi, b["len"], 1, SP1)):
        (ny, nz), dd = sp[1], sp[2]
        zl, zh = -_HB - 1, _HB + 1
        ycut = lambda zr: KICK_HY + (dd - nz * zr) / ny          # 斜切平面在此 z 的 Y (收起座標)
        wedge_cut = ("xprism", [(ycut(zl), hz + zl), (ycut(zh), hz + zh), (ytip - 10, hz + zh), (ytip - 10, hz + zl)],
                     x - hw - 1, x + hw + 1)
        strips.append(solid(f"KickstandStrip{nm}_{side}_TPU",
                            [("box", x - hw, x + hw, ytip - sp[4] - 0.5, ytip + ln, zt0 - b["flap"], zt1 + b["flap"])],
                            [("box", x - hw - 1, x + hw + 1, ytip, ytip + ln + 1, zt0, zt1), wedge_cut],
                            "KBS_Soft_TPU", MAT["strip"], role="printed", material="TPU95A", part="KickstandStrip",
                            kickstand=True, stage=stage))
    # PETG 列印插銷: 圓帽在 -X 外側, 開口倒鉤穿出 +X 側壁後勾住外側面; 底部削平方便躺著列印
    ph = KICK_PIN_HW
    xw0, xw1 = x - KICK_W / 2 - 3, x + KICK_W / 2 + 3          # 收納座兩側外表面
    solid(f"KickPin_{side}_PETG",
          [("xcyl", KICK_HY, hz, ph["head_r"], xw0 - ph["head_t"], xw0),
           ("xcyl", KICK_HY, hz, KICK_PIN / 2, xw0 - 0.01, xw1 + ph["lip_t"]),   # 銷桿穿到唇尾, 唇與桿一體 (v1.9.1)
           ("xcyl", KICK_HY, hz, ph["lip_r"], xw1 + 0.05, xw1 + ph["lip_t"])],
          [("box", xw1 + ph["lip_t"] - ph["slot_len"], xw1 + ph["lip_t"] + 1, KICK_HY - ph["slot"] / 2, KICK_HY + ph["slot"] / 2,
            hz - 4, hz + 4),
           ("box", xw0 - 3, xw1 + 3, KICK_HY - 4, KICK_HY + 4, hz - 4, hz - KICK_PIN / 2 + ph["flat"])],
          "KBS_Skeleton_PETG", MAT["petg"], role="printed", material="PETG", part="KickPin")
    hinge = Vector((x, KICK_HY, hz))
    for o in [outer, inner] + strips:
        o.data.transform(Matrix.Translation(-hinge))
        o.location = hinge
        o["deploy"] = _TH                    # 展開: 繞鉸鏈 +θ (尖端往下、朝前)
        o.rotation_euler.x = _TH if KICK_DEPLOYED else 0.0

# ------------------------------------------------------------------ USB 禁區 (Keep-out)
KO = {}
def keepout(name, x0, x1, y0, y1, z0, z1, kb, M=None):
    bm = bmesh.new(); bm_box(bm, x0, x1, y0, y1, z0, z1)
    KO[name] = make_obj(name, bm, "KBS_KeepOut", MAT["keepout"], role="keepout", kb=kb)
    if M is not None:
        KO[name].matrix_world = M      # 隨傾斜的鍵盤一起轉

mz = M_Z0 + M_USBZ
keepout("KeepOut_Muse_USB", M_USBX - PST_WH[0] / 2 - 1, M_USBX + PST_WH[0] / 2 + 1, M_BACK + 0.05, MUSE_PLUG_END_Y + INS,
        mz - PST_WH[1] / 2 - 1, mz + PST_WH[1] / 2 + 1, "muse")
keepout("KeepOut_Fn_USB90", *KO_FN_L, "fn", M_F)
keepout("KeepOut_F20_USB", *KO_N_L, "f20", M_N)

# ------------------------------------------------------------------ 線材 (Ø4)
CAB_Z = -DESK + CAB_D / 2                    # 線材最後平放在桌面上
EXIT_Y = RISER_Y1 + 60


def s_curve(x, y0, z0, z1, R, n=8):
    """由 (y0,z0) 沿 +Y 以兩段半徑 R 圓弧下降到 z1"""
    h = z0 - z1
    th = math.acos(max(-1.0, 1 - h / (2 * R)))
    ye = y0 + 2 * R * math.sin(th)
    a = [(x, y0 + R * math.sin(th * i / n), z0 - R * (1 - math.cos(th * i / n))) for i in range(n + 1)]
    b = [(x, ye - R * math.sin(th * i / n), z1 + R * (1 - math.cos(th * i / n))) for i in range(n - 1, -1, -1)]
    return a + b


def cable(name, pts, m):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts):
        p.co = (*c, 1)
    cu.bevel_depth = CAB_D / 2; cu.bevel_resolution = 4; cu.use_fill_caps = True
    ob = bpy.data.objects.new(name, cu); COLL["KBS_Cables"].objects.link(ob)
    cu.materials.append(m); ob["role"] = "cable"
    return ob


mp = [(M_USBX, M_BACK + PST[0], mz)] + s_curve(M_USBX, MUSE_PLUG_END_Y, mz, CAB_Z, BEND_R) + [(M_USBX, EXIT_Y, CAB_Z)]
cable("Cable_Muse65", mp, MAT["cab_m"])
# 功能列 / F20 的插頭隨鍵盤傾斜 6.5°: 插頭與應力消除段沿傾斜方向, 之後才往下彎
fz_l = FZ0 + F_USBZ
f_a = M_F @ Vector((FN_CAB_X, FYCL + P90[0] / 2, fz_l))
f_b = M_F @ Vector((FN_CAB_X, FYCL + P90[0] / 2 + 10, fz_l))
fp = [tuple(f_a)] + s_curve(FN_CAB_X, f_b.y, f_b.z, CAB_Z, BEND_R) + [(FN_CAB_X, EXIT_Y, CAB_Z)]
cable("Cable_FnBar", fp, MAT["cab_fn"])
nz_l = N_Z0 + N_USBZ
n_a = M_N @ Vector((N_CAB_X, N_D + PST[0], nz_l))
n_b = M_N @ Vector((N_CAB_X, N_D + PST[0] + PST[1], nz_l))
np_ = [tuple(n_a)] + s_curve(N_CAB_X, n_b.y, n_b.z, CAB_Z, BEND_R) + [(N_CAB_X, EXIT_Y, CAB_Z)]
cable("Cable_F20", np_, MAT["cab_n"])

# 刪除暫存集合
bpy.data.collections.remove(COLL["KBS_Temp"])

# ------------------------------------------------------------------ 檢查
dg = bpy.context.evaluated_depsgraph_get()
objs = [o for o in root.all_objects if o.get("role")]


def bvh(o):
    """以世界座標建立 (含物件的傾斜/位移矩陣)"""
    e = o.evaluated_get(dg)
    me = e.to_mesh()
    t = BVHTree.FromPolygons([e.matrix_world @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    e.to_mesh_clear()
    return t


def wverts(o):
    e = o.evaluated_get(dg)
    me = e.to_mesh()
    vs = [e.matrix_world @ v.co for v in me.vertices]
    e.to_mesh_clear()
    return vs


def aabb(o):
    vs = wverts(o)
    return [min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)]


TREES = {o.name: bvh(o) for o in objs}
printed = [o for o in objs if o["role"] == "printed"]
kbd = [o for o in objs if o["role"] == "keyboard"]
kos = [o for o in objs if o["role"] == "keepout"]
cabs = [o for o in objs if o["role"] == "cable"]
report = {"interference": [], "notes": []}


def ov(a, b):
    return len(TREES[a.name].overlap(TREES[b.name])) > 0


for k in kbd:
    for p in printed:
        if ov(k, p):
            designed = (k.name.endswith("_Feet") and "FootCup" in p.name) or (k.name == "FnBar_Case" and "FnPad" in p.name)
            report["interference"].append({"a": k.name, "b": p.name, "type": "designed_contact(腳墊坐於TPU杯底)" if designed else "CLASH"})
for ko in kos:
    for o in printed + kbd + cabs:
        if o.get("kb") == ko["kb"] and o["role"] == "keyboard":
            continue
        if o["role"] == "cable":
            continue
        if ov(ko, o):
            report["interference"].append({"a": ko.name, "b": o.name, "type": "CLASH"})
for c in cabs:
    for o in printed + kbd:
        if ov(c, o):
            report["interference"].append({"a": c.name, "b": o.name, "type": "CLASH"})
# 鍵盤之間
for i, a in enumerate(kbd):
    for b in kbd[i + 1:]:
        if a["kb"] != b["kb"] and ov(a, b):
            report["interference"].append({"a": a.name, "b": b.name, "type": "CLASH"})

# 底部 / 玻璃背板間隙: 鍵盤投影內硬質件最高點
def footprint_clear(x0, x1, y0, y1, z_case_c, feet_pts, fd):
    z_case = z_case_c if callable(z_case_c) else (lambda y, c=z_case_c: c)
    worst_rigid, worst_tpu = 1e9, 1e9
    for p in printed:
        for v in wverts(p):
            if x0 + 0.5 < v.x < x1 - 0.5 and y0 + 0.5 < v.y < y1 - 0.5:
                if p["material"] == "PETG":
                    worst_rigid = min(worst_rigid, z_case(v.y) - v.z)
                else:
                    near_foot = any((Vector((v.x, v.y)) - Vector(f)).length < CUP_OD / 2 + 0.1 for f in feet_pts)
                    if not near_foot:
                        worst_tpu = min(worst_tpu, z_case(v.y) - v.z)
    return round(worst_rigid, 3), (round(worst_tpu, 3) if worst_tpu < 1e8 else None)

report["bottom_clearance_mm"] = {
    "muse_rigid_min": footprint_clear(0, M_W, 0, M_D, M_Z0, M_FEET, M_FD)[0],
    "f20_rigid_min": footprint_clear(N_X0, N_X0 + N_W, 0, N_D * COS_D, f20_bottom_true, N_FEET, N_FD)[0],   # 含前後下倒角
    "note": "硬質件與外殼底面最小距離; 唯一受力點為原廠腳墊 → TPU 杯",
}
_rear_edge = muse_relief_z(M_BACK) - M_Z0
report["muse_bottom"] = {
    "relief_slope_deg": round(math.degrees(math.atan(M_RELIEF)), 2),
    "rear_face_bottom_edge_above_case_bottom": round(_rear_edge, 2),
    "usb_center_above_case_bottom": M_USBZ,
    "usb_receptacle_bottom_margin_to_edge": round(M_USBZ - 1.6 - _rear_edge, 2),
    "rear_stop_liner_z_above_case_bottom": [round(STOP_Z0 - M_Z0, 2), round(STOP_Z1 - M_Z0, 2)],
    "feet": [{"c": [round(x, 1), round(y, 1)], "LxW": [L, W]} for (x, y, L, W) in M_FEET_S],
    "note": "唯一受力點 = 4 顆原廠止滑墊 → TPU 長條杯; 凸起 (配重/玻璃) 區不接觸",
}
# 拆卸路徑: 鍵盤投影往 +Z 掃掠
def sweep(kb, x0, x1, y0, y1, z0c):
    """鍵盤外殼投影由外殼底面 (可為斜面) 往上 100 mm 的掃掠體, 與其他物件做網格相交 + 頂點包含檢查"""
    zf = z0c if callable(z0c) else (lambda y, c=z0c: c)
    # 底面沿 Y 分段取樣 (底面可為折線, 例如含倒角), 頂面為 +100 mm
    ys = sorted(set([y0, y1] + [y0 + (y1 - y0) * k / 60 for k in range(61)]))
    prof = [(y, zf(y) + 0.05) for y in ys] + [(y, zf(y) + 100) for y in reversed(ys)]
    bm = bmesh.new()
    a_ = [bm.verts.new((x0, y, z)) for (y, z) in prof]
    b_ = [bm.verts.new((x1, y, z)) for (y, z) in prof]
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a_[i], a_[j], b_[j], b_[i]))
    bm.faces.new(a_); bm.faces.new(list(reversed(b_)))
    me = bpy.data.meshes.new("sweep_tmp"); bm.to_mesh(me); bm.free()
    t = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    bpy.data.meshes.remove(me)
    hits = []
    for o in printed + kos + kbd:
        if o.get("kb") == kb:
            continue
        inside = any(x0 < v.x < x1 and y0 < v.y < y1 and v.z > zf(v.y) + 0.05 for v in wverts(o))
        if inside or t.overlap(TREES[o.name]):
            hits.append(o.name)
    return hits

report["removal_path_hits"] = {
    # Muse 分兩段掃掠: 內縮下殼從外殼底面往上, 上框從上框下緣往上
    "muse": sorted(set(sweep("muse", M_STEP, M_W - M_STEP, M_STEP, M_BACK, M_Z0) +
                       sweep("muse", 0, M_W, 0, M_D, muse_band_bottom))),
    "fn": sweep("fn", FX0, FX1, FY0, FY1, fn_bottom),
    "f20": sweep("f20", N_X0, N_X0 + N_W, 0, N_D * COS_D, f20_bottom_true),   # 含前後下倒角
}
# 列印平台
report["print_bed"] = {}
for o in printed + [bpy.data.objects["TestCoupon_Tolerance_PETG"]]:
    lo, hi = aabb(o)
    s = [round(hi[i] - lo[i], 1) for i in range(3)]
    report["print_bed"][o.name] = {"size": s, "fits": max(s[0], s[1]) <= BED}
# 流形檢查
report["non_manifold_edges"] = {}
for o in printed:
    b2 = bmesh.new(); b2.from_mesh(o.data)
    n = sum(1 for e in b2.edges if not e.is_manifold); b2.free()
    if n:
        report["non_manifold_edges"][o.name] = n
# 高度 / 傾角
report["height_match"] = {
    "muse_keycap_top_front_back": [round(muse_cap_top(M_KMF), 2), round(muse_cap_top(M_KMF + 5 * U), 2)],
    "f20_keycap_plane_offset_vs_muse": round(N_Z0 - N_Z0_PLANE, 3),
    "fn_keycap_top_center": round(F_TOP, 2),
    "muse_extrapolated_plane_at_fn": round(F_TOP_PLANE, 2),
    "fn_above_muse_plane_mm": round(F_TOP - F_TOP_PLANE, 2),
    "tilt_deg": {"muse": round(math.degrees(M_TILT), 2), "f20": round(math.degrees(N_TILT), 2), "fn": round(math.degrees(A), 2)},
    "muse_total_height_on_skeleton": round(M_Z0 + M_HB + M_CAP, 2),
}
report["layout"] = {
    "fn_x": [round(FX0, 2), round(FX1, 2)], "fn_y": [round(FY0, 2), round(FY1, 2)], "fn_bottom_z": round(FZ0, 2),
    "f20_x0": N_X0, "f20_front_bottom_z": round(N_Z0, 2), "f20_boss_heights_above_beam": N_BOSS,
    "fn_front_gap_to_muse_top_bottom": [FN_GAP, round(FY0 - M_D, 2)],
    "overall_xy": None,
}
allv = [v for o in printed + kbd for v in wverts(o)]
report["layout"]["overall_xy"] = {
    "x": [round(min(v.x for v in allv), 1), round(max(v.x for v in allv), 1)],
    "y": [round(min(v.y for v in allv), 1), round(max(v.y for v in allv), 1)],
    "z_max": round(max(v.z for v in allv), 1),
}
report["cable_bend_radius_mm"] = BEND_R
report["desk_z"] = -DESK
report["kick_barrel_bottom_above_desk"] = round(KICK_HZ - KICK_BARREL_R + DESK, 2)
report["lowest_point_folded"] = round(min(v.z for o in printed if not o.get("kickstand") for v in wverts(o)), 2)
report["heights_above_desk"] = {
    "muse_keycap_front_back": [round(muse_cap_top(M_KMF) + DESK, 2), round(muse_cap_top(M_KMF + 5 * U) + DESK, 2)],
    "fn_keycap_top": round(F_TOP + DESK, 2),
    "fn_vs_muse_plane_mm": round(F_TOP - F_TOP_PLANE, 2),
}
FRONT_PAD_Y = 17.0
kick_extra = math.degrees(SP1[0])
kick_extra2 = math.degrees(SP2[0])
report["kickstand"] = {"stage1_inner": {"lift_mm": KICK_LIFT, "tilt_deg": round(math.degrees(M_TILT) + kick_extra, 2),
                                        "leg_mm": round(KICK_LEG, 2), "width_mm": round(KICK_WI, 2)},
                       "stage2_outer": {"lift_mm": KICK_LIFT2, "tilt_deg": round(math.degrees(M_TILT) + kick_extra2, 2),
                                        "leg_mm": round(KICK_LEG2, 2), "width_mm": KICK_W},
                       "folded_tilt_deg": round(math.degrees(M_TILT), 2), "acute_angle_rear_deg": KICK_ANG, "deploy_rotation_deg": round(math.degrees(_TH), 1),
                       "pod_y": [round(POD_Y0, 2), round(POD_Y1, 2)], "spur_r": round(KICK_SPUR_R, 2), "hinge_z": KICK_HZ}

with open(os.path.join(OUT, "parameters.json"), "w", encoding="utf-8") as f:
    json.dump(P, f, ensure_ascii=False, indent=2)
with open(os.path.join(OUT, "check_report.json"), "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=2)
result = report
