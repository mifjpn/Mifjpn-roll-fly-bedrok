from pathlib import Path
import numpy as np
from PIL import Image

from roll_solver import fbm_2d, height_to_normal_dx, save_mono_wav, save_pbr_triplet, write_json_nobom


def build_barrel_roll_flight_animations(pack_root: Path):
    anim_dir = pack_root / "animations"

    toggle_cond = "((!q.is_item_equipped('main_hand') || q.is_item_name_any('slot.weapon.mainhand', 0, 'minecraft:firework_rocket')) && !q.is_sneaking)"

    root_calc = (
        "(v.mif_roll_prev_yaw = v.mif_roll_prev_yaw ?? q.body_y_rotation; "
        "v.mif_yaw_raw = q.body_y_rotation - v.mif_roll_prev_yaw; "
        "v.mif_yaw_step = v.mif_yaw_raw > 180.0 ? v.mif_yaw_raw - 360.0 : (v.mif_yaw_raw < -180.0 ? v.mif_yaw_raw + 360.0 : v.mif_yaw_raw); "
        "v.mif_roll_prev_yaw = q.body_y_rotation; "
        "v.mif_turn_rate = math.clamp((v.mif_turn_rate ?? 0.0) * 0.84 + v.mif_yaw_step * 0.95, -55.0, 55.0); "
        "v.mif_roll_gate = (v.mif_roll_gate ?? 1.0) * 0.82 + (" + toggle_cond + " ? 0.18 : 0.0); "
        "v.mif_spin_acc = (v.mif_spin_acc ?? 0.0) + (v.mif_roll_gate > 0.5 ? (math.abs(v.mif_turn_rate) > 16.0 ? (v.mif_turn_rate > 0.0 ? 12.5 : -12.5) : 0.0) : 0.0); "
        "v.mif_spin_acc = (math.abs(v.mif_turn_rate) <= 16.0 || v.mif_roll_gate <= 0.5) ? (v.mif_spin_acc * 0.85) : v.mif_spin_acc; "
        "return 0.0;)"
    )

    wing_calc = (
        "(v.mif_ew_prev = v.mif_ew_prev ?? q.body_y_rotation; "
        "v.mif_ew_d = q.body_y_rotation - v.mif_ew_prev; "
        "v.mif_ew_s = v.mif_ew_d > 180.0 ? v.mif_ew_d - 360.0 : (v.mif_ew_d < -180.0 ? v.mif_ew_d + 360.0 : v.mif_ew_d); "
        "v.mif_ew_prev = q.body_y_rotation; "
        "v.mif_ew_rate = math.clamp((v.mif_ew_rate ?? 0.0) * 0.84 + v.mif_ew_s * 0.95, -50.0, 50.0); "
        "v.mif_ew_on = " + toggle_cond + " ? 1.0 : 0.0; "
        "return 15.0 + math.cos(q.life_time * 320.0) * 1.4 * v.mif_ew_on + (q.is_sneaking ? 18.0 : 0.0);)"
    )

    glide_tp = {
        "format_version": "1.8.0",
        "animations": {
            "animation.player.glide": {
                "loop": True,
                "bones": {
                    "root": {
                        "position": ["0.0", root_calc, "0.0"],
                        "rotation": [
                            "90.0 + q.target_x_rotation + v.mif_roll_gate * math.sin(q.life_time * 180.0) * 1.6",
                            "v.mif_roll_gate * (-v.mif_turn_rate * 1.35 - v.mif_spin_acc)",
                            "0.0"
                        ]
                    },
                    "head": {
                        "rotation": [
                            "math.clamp(q.target_x_rotation - 45.0, -75.0, 35.0)",
                            "math.clamp(q.target_y_rotation, -45.0, 45.0)",
                            "v.mif_roll_gate * math.clamp(v.mif_turn_rate * 0.35, -18.0, 18.0)"
                        ]
                    },
                    "leftarm": {
                        "rotation": [
                            "q.is_sneaking ? -28.0 : (14.0 + v.mif_roll_gate * math.clamp(-v.mif_turn_rate * 0.45, -24.0, 24.0))",
                            "0.0",
                            "q.is_sneaking ? -58.0 : (-18.0 - v.mif_roll_gate * (6.0 + math.abs(v.mif_turn_rate) * 0.42))"
                        ]
                    },
                    "rightarm": {
                        "rotation": [
                            "q.is_sneaking ? -28.0 : (14.0 + v.mif_roll_gate * math.clamp(v.mif_turn_rate * 0.45, -24.0, 24.0))",
                            "0.0",
                            "q.is_sneaking ? 58.0 : (18.0 + v.mif_roll_gate * (6.0 + math.abs(v.mif_turn_rate) * 0.42))"
                        ]
                    },
                    "leftleg": {
                        "rotation": [
                            "math.sin(q.life_time * 240.0) * 2.2 * v.mif_roll_gate",
                            "0.0",
                            "-3.5 - (q.is_sneaking ? 12.0 : 0.0)"
                        ]
                    },
                    "rightleg": {
                        "rotation": [
                            "-math.sin(q.life_time * 240.0) * 2.2 * v.mif_roll_gate",
                            "0.0",
                            "3.5 + (q.is_sneaking ? 12.0 : 0.0)"
                        ]
                    }
                }
            },
            "animation.elytra.gliding": {
                "loop": True,
                "bones": {
                    "left_wing": {
                        "position": ["5.0", "0.0", "0.0"],
                        "rotation": [
                            wing_calc,
                            "v.mif_ew_on * math.clamp(-v.mif_ew_rate * 0.28, -14.0, 14.0)",
                            "-22.0 - math.abs(q.vertical_speed) * 14.0 - (q.is_sneaking ? 26.0 : 0.0) - v.mif_ew_on * (math.clamp(v.mif_ew_rate * 0.45, -18.0, 22.0) + math.sin(q.life_time * 420.0) * 1.8)"
                        ]
                    },
                    "right_wing": {
                        "position": ["-5.0", "0.0", "0.0"],
                        "rotation": [
                            "15.0 + math.cos(q.life_time * 320.0) * 1.4 * v.mif_ew_on + (q.is_sneaking ? 18.0 : 0.0)",
                            "v.mif_ew_on * math.clamp(-v.mif_ew_rate * 0.28, -14.0, 14.0)",
                            "22.0 + math.abs(q.vertical_speed) * 14.0 + (q.is_sneaking ? 26.0 : 0.0) + v.mif_ew_on * (math.clamp(-v.mif_ew_rate * 0.45, -18.0, 22.0) + math.sin(q.life_time * 420.0) * 1.8)"
                        ]
                    }
                }
            }
        }
    }
    write_json_nobom(anim_dir / "mifjpn_roll_fly_chase.animation.json", glide_tp)


def build_aero_elytra_and_rocket_3d_pbr(pack_root: Path):
    ent_dir = pack_root / "textures" / "entity"
    w, h_px = 256, 128
    ux = np.linspace(0.0, 64.0, w, endpoint=False, dtype=np.float32)
    vy = np.linspace(0.0, 32.0, h_px, endpoint=False, dtype=np.float32)
    v, u = np.meshgrid(vy, ux, indexing="ij")

    in_wing_box = (u >= 22.0) & (u < 46.0) & (v >= 0.0) & (v < 22.5)
    local_x = np.where(u < 35.0, (u - 24.0) / 10.0, (u - 36.0) / 10.0)
    local_y = (v - 2.0) / 20.0

    taper_limit = 1.02 - 0.36 * np.power(np.clip(local_y, 0.0, 1.0), 1.65)
    in_membrane = in_wing_box & (local_y >= -0.1) & (local_y <= 1.0) & (local_x <= taper_limit)

    weave = fbm_2d(u * 1.8, v * 1.8, octaves=4, seed=601)
    feather_ribs = np.abs(np.sin((local_y * 7.5 - local_x * 1.8) * np.pi)) < 0.14
    leading_spar = (local_x >= -0.2) & (local_x <= 0.16)
    cyan_trim = np.abs(local_x - (taper_limit - 0.09)) < 0.045

    membrane_col = np.array([0.20, 0.24, 0.31], np.float32) * (0.82 + 0.30 * weave[..., None])
    spar_col = np.array([0.66, 0.72, 0.80], np.float32) * (0.84 + 0.26 * weave[..., None])
    trim_col = np.array([0.28, 0.88, 0.98], np.float32)

    rgb = np.where(in_membrane[..., None], membrane_col, 0.0)
    rgb = np.where((in_membrane & feather_ribs)[..., None], np.clip(membrane_col * 1.28, 0.0, 1.0), rgb)
    rgb = np.where((in_membrane & leading_spar)[..., None], np.clip(spar_col, 0.0, 1.0), rgb)
    rgb = np.where((in_membrane & cyan_trim)[..., None], trim_col, rgb)

    h_map = np.where(in_membrane, 0.46 + weave * 0.12, 0.0)
    h_map = np.where(in_membrane & feather_ribs, 0.66, h_map)
    h_map = np.where(in_membrane & leading_spar, 0.82, h_map)
    h_map = np.where(in_membrane & cyan_trim, 0.74, h_map)

    m_map = np.where(in_membrane & leading_spar, 238.0, np.where(in_membrane & feather_ribs, 180.0, 35.0))
    e_map = np.where(in_membrane & cyan_trim, 168.0, 0.0)
    r_map = np.where(in_membrane & leading_spar, 34.0, np.where(in_membrane, 78.0, 200.0))

    save_pbr_triplet(
        ent_dir, "elytra",
        np.concatenate([np.clip(np.rint(np.clip(rgb, 0.0, 1.0) * 255.0), 0, 255).astype(np.uint8), np.where(in_membrane, 255, 0).astype(np.uint8)[..., None]], axis=-1),
        height_to_normal_dx(h_map, strength=3.8),
        np.stack([
            np.clip(np.rint(m_map), 0, 255).astype(np.uint8),
            np.clip(np.rint(e_map), 0, 255).astype(np.uint8),
            np.clip(np.rint(r_map), 0, 255).astype(np.uint8),
            np.full((h_px, w), 255, dtype=np.uint8)
        ], axis=-1)
    )

    items_dir = pack_root / "textures" / "items"
    res = 128
    yy, xx = np.meshgrid(np.linspace(-1.0, 1.0, res, dtype=np.float32), np.linspace(-1.0, 1.0, res, dtype=np.float32), indexing="ij")
    ni = fbm_2d((xx + 1.0) * 12.0, (yy + 1.0) * 12.0, octaves=4, seed=641)

    for is_broken, istem in [(False, "elytra"), (True, "broken_elytra")]:
        ax = np.abs(xx)
        wing_d = ((ax - 0.28) / 0.34) ** 2 + ((yy - 0.04 - ax * 0.24) / 0.68) ** 2
        yoke = (ax <= 0.24) & (yy >= -0.62) & (yy <= -0.34)
        mask = ((wing_d <= 1.0) & (ax >= 0.05)) | yoke
        if is_broken:
            tear = (np.sin(yy * 18.0 + ax * 14.0) > 0.55) & (yy > 0.15)
            mask = mask & (~tear)

        edge_glow = mask & (wing_d >= 0.76) & (~is_broken)
        ec = np.array([0.24, 0.29, 0.38], np.float32) * (0.78 + 0.34 * ni[..., None])
        irgb = np.where(mask[..., None], np.clip(ec * (1.12 - 0.35 * wing_d[..., None]), 0.0, 1.0), 0.0)
        irgb = np.where(yoke[..., None], np.array([0.74, 0.78, 0.84], np.float32), irgb)
        irgb = np.where(edge_glow[..., None], np.array([0.32, 0.90, 1.00], np.float32), irgb)

        ih = np.where(yoke, 0.82, np.where(mask, 0.56 + (1.0 - wing_d) * 0.22, 0.0))
        save_pbr_triplet(
            items_dir, istem,
            np.concatenate([np.clip(np.rint(irgb * 255.0), 0, 255).astype(np.uint8), np.where(mask, 255, 0).astype(np.uint8)[..., None]], axis=-1),
            height_to_normal_dx(ih, strength=3.8),
            np.stack([
                np.where(yoke, 236, 48).astype(np.uint8),
                np.where(edge_glow, 165, 0).astype(np.uint8),
                np.where(yoke, 36, 82).astype(np.uint8),
                np.full((res, res), 255, dtype=np.uint8)
            ], axis=-1)
        )

    in_cone = (yy >= -0.78) & (yy <= -0.38) & (np.abs(xx) <= np.clip((yy + 0.78) * 0.72, 0.02, 0.30))
    in_tube = (yy > -0.38) & (yy <= 0.38) & (np.abs(xx) <= 0.23)
    in_fins = (yy > 0.14) & (yy <= 0.48) & (np.abs(xx) >= 0.22) & (np.abs(xx) <= 0.40 - (0.48 - yy) * 0.4)
    in_fuse = (yy > 0.38) & (yy <= 0.74) & (np.abs(xx - 0.06 * np.sin(yy * 14.0)) <= 0.045)
    in_spark = ((xx - 0.04) ** 2 + (yy - 0.74) ** 2) <= 0.008
    rmask = in_cone | in_tube | in_fins | in_fuse | in_spark

    stripes = np.sin((yy * 10.0 + xx * 5.0) * np.pi) > 0.0
    tube_c = np.where(stripes[..., None], np.array([0.92, 0.24, 0.22], np.float32), np.array([0.95, 0.94, 0.90], np.float32))
    cyl_r = np.sqrt(np.clip(1.0 - (xx / 0.26) ** 2, 0.0, 1.0))

    rrgb = np.zeros((res, res, 3), dtype=np.float32)
    rrgb = np.where(in_tube[..., None], np.clip(tube_c * (0.68 + 0.40 * cyl_r[..., None]), 0.0, 1.0), rrgb)
    rrgb = np.where((in_cone | in_fins)[..., None], np.array([0.84, 0.20, 0.18], np.float32) * (0.76 + 0.32 * ni[..., None]), rrgb)
    rrgb = np.where(in_fuse[..., None], np.array([0.48, 0.40, 0.30], np.float32), rrgb)
    rrgb = np.where(in_spark[..., None], np.array([0.38, 0.96, 1.00], np.float32), rrgb)

    rh = np.where(in_cone | in_tube, 0.56 + cyl_r * 0.26, np.where(in_fins, 0.64, 0.40))
    save_pbr_triplet(
        items_dir, "fireworks",
        np.concatenate([np.clip(np.rint(np.clip(rrgb, 0.0, 1.0) * 255.0), 0, 255).astype(np.uint8), np.where(rmask, 255, 0).astype(np.uint8)[..., None]], axis=-1),
        height_to_normal_dx(rh, strength=3.8),
        np.stack([
            np.where(in_cone, 180, 0).astype(np.uint8),
            np.where(in_spark, 245, 0).astype(np.uint8),
            np.where(in_cone, 44, 132).astype(np.uint8),
            np.full((res, res), 255, dtype=np.uint8)
        ], axis=-1)
    )

    s = 64
    ay, ax_g = np.meshgrid(np.linspace(0.0, 1.0, s, endpoint=False, dtype=np.float32), np.linspace(0.0, 1.0, s, endpoint=False, dtype=np.float32), indexing="ij")
    tl = (ax_g < 0.5) & (ay < 0.5)
    tr = (ax_g >= 0.5) & (ay < 0.5)
    bl = (ax_g < 0.5) & (ay >= 0.5)
    br = (ax_g >= 0.5) & (ay >= 0.5)

    st_p = np.sin((ax_g * 14.0 + ay * 14.0) * np.pi) > 0.0
    a_rgb = np.zeros((s, s, 3), dtype=np.float32)
    a_rgb = np.where(tl[..., None], np.where(st_p[..., None], np.array([0.90, 0.22, 0.20], np.float32), np.array([0.95, 0.95, 0.92], np.float32)), a_rgb)
    a_rgb = np.where(tr[..., None], np.array([0.82, 0.18, 0.18], np.float32), a_rgb)
    a_rgb = np.where(bl[..., None], np.array([0.30, 0.33, 0.38], np.float32), a_rgb)
    a_rgb = np.where(br[..., None], np.array([0.32, 0.94, 1.00], np.float32), a_rgb)

    ent_sub = ent_dir / "mifjpn_roll_fly"
    save_pbr_triplet(
        ent_sub, "aero_booster_rocket",
        np.concatenate([np.clip(np.rint(a_rgb * 255.0), 0, 255).astype(np.uint8), np.full((s, s, 1), 255, dtype=np.uint8)], axis=-1),
        height_to_normal_dx(np.where(br, 0.80, 0.55), strength=3.4),
        np.stack([
            np.where(bl | tr, 225, 20).astype(np.uint8),
            np.where(br, 242, 0).astype(np.uint8),
            np.where(bl | tr, 42, 110).astype(np.uint8),
            np.full((s, s), 255, dtype=np.uint8)
        ], axis=-1)
    )

    write_json_nobom(pack_root / "models" / "entity" / "mifjpn_aero_rocket.geo.json", {
        "format_version": "1.12.0",
        "minecraft:geometry": [{
            "description": {
                "identifier": "geometry.mifjpn.aero_rocket",
                "texture_width": 64,
                "texture_height": 64,
                "visible_bounds_width": 2,
                "visible_bounds_height": 2,
                "visible_bounds_offset": [0, 0.4, 0]
            },
            "bones": [
                {"name": "root_item", "pivot": [0, 0, 0], "binding": "q.item_slot_to_bone_name(c.item_slot)"},
                {
                    "name": "rocket_body",
                    "parent": "root_item",
                    "pivot": [0.0, 4.0, 0.0],
                    "cubes": [
                        {"origin": [-0.35, -3.5, -0.35], "size": [0.7, 4.2, 0.7], "uv": [0, 32]},
                        {"origin": [-1.25,  0.5, -1.25], "size": [2.5, 6.4, 2.5], "uv": [0, 0]},
                        {"origin": [-1.55,  6.8, -1.55], "size": [3.1, 1.6, 3.1], "uv": [32, 0]},
                        {"origin": [-0.95,  8.4, -0.95], "size": [1.9, 1.5, 1.9], "uv": [32, 0]},
                        {"origin": [-2.2,   0.8, -0.25], "size": [4.4, 2.2, 0.5], "uv": [32, 0]},
                        {"origin": [-0.25,  0.8, -2.2],  "size": [0.5, 2.2, 4.4], "uv": [32, 0]}
                    ]
                },
                {
                    "name": "gyro_ring",
                    "parent": "rocket_body",
                    "pivot": [0.0, 4.2, 0.0],
                    "cubes": [
                        {"origin": [-1.65, 3.8, -1.65], "size": [3.3, 0.7, 3.3], "uv": [32, 32]}
                    ]
                }
            ]
        }]
    })

    write_json_nobom(pack_root / "animations" / "mifjpn_aero_rocket.animation.json", {
        "format_version": "1.8.0",
        "animations": {
            "animation.mifjpn.aero_rocket.fp": {
                "loop": True,
                "bones": {
                    "root_item": {
                        "position": [1.7, -2.5, -1.6],
                        "rotation": [
                            "10.0 + (q.is_gliding ? q.target_x_rotation * 0.18 : 0.0)",
                            "-20.0",
                            "-4.0 + (q.is_gliding && !q.is_sneaking ? math.sin(q.life_time * 180.0) * 4.5 : 0.0)"
                        ],
                        "scale": 0.70
                    },
                    "gyro_ring": {
                        "rotation": ["0.0", "q.is_gliding && !q.is_sneaking ? q.life_time * 360.0 : 0.0", "0.0"]
                    }
                }
            },
            "animation.mifjpn.aero_rocket.tp": {
                "loop": True,
                "bones": {
                    "root_item": {
                        "position": [0.0, 1.0, -1.0],
                        "rotation": [78.0, 0.0, 0.0],
                        "scale": 0.66
                    },
                    "gyro_ring": {
                        "rotation": ["0.0", "q.is_gliding && !q.is_sneaking ? q.life_time * 360.0 : 0.0", "0.0"]
                    }
                }
            }
        }
    })

    write_json_nobom(pack_root / "attachables" / "firework_rocket.attachable.json", {
        "format_version": "1.10.0",
        "minecraft:attachable": {
            "description": {
                "identifier": "minecraft:firework_rocket",
                "materials": {
                    "default": "entity_alphatest",
                    "enchanted": "entity_alphatest_glint"
                },
                "textures": {
                    "default": "textures/entity/mifjpn_roll_fly/aero_booster_rocket",
                    "enchanted": "textures/misc/enchanted_item_glint"
                },
                "geometry": {
                    "default": "geometry.mifjpn.aero_rocket"
                },
                "animations": {
                    "fp": "animation.mifjpn.aero_rocket.fp",
                    "tp": "animation.mifjpn.aero_rocket.tp"
                },
                "scripts": {
                    "animate": [
                        {"fp": "c.is_first_person"},
                        {"tp": "!c.is_first_person"}
                    ]
                },
                "render_controllers": ["controller.render.default"]
            }
        }
    })


def build_procedural_jetstream_wind_and_booster_audio(pack_root: Path):
    snd_dir = pack_root / "sounds" / "mifjpn_roll"
    sr = 22050
    rng = np.random.default_rng(20261222)

    dur_w = 2.0
    n_w = int(sr * dur_w)
    t_w = np.linspace(0.0, dur_w, n_w, endpoint=False, dtype=np.float32)
    freqs = np.fft.rfftfreq(n_w, d=1.0 / sr)
    spec = (rng.standard_normal(freqs.shape[0]) + 1j * rng.standard_normal(freqs.shape[0])).astype(np.complex64)
    band = np.exp(-0.5 * ((freqs - 340.0) / 240.0) ** 2) + 0.35 * np.exp(-0.5 * ((freqs - 820.0) / 420.0) ** 2)
    band[0] = 0.0
    wind = np.fft.irfft(spec * band, n=n_w).astype(np.float32)
    wind /= max(float(np.max(np.abs(wind))), 1e-6)
    mod = 0.78 + 0.22 * np.sin(2.0 * np.pi * 1.0 * t_w)
    save_mono_wav(snd_dir / "elytra_slipstream.wav", wind * mod * 0.46, sample_rate=sr)

    t_b = np.linspace(0.0, 0.52, int(sr * 0.52), endpoint=False, dtype=np.float32)
    env_b = np.power(np.maximum(0.0, np.sin(np.pi * np.power(t_b / 0.52, 0.55))), 1.7)
    jet_noise = np.convolve(rng.standard_normal(t_b.shape[0]).astype(np.float32), np.array([0.15, 0.25, 0.35, 0.25], np.float32), mode="same")
    turbine = np.sin(2.0 * np.pi * (240.0 * t_b + 380.0 * t_b * t_b)) * 0.28
    save_mono_wav(snd_dir / "booster_launch.wav", (jet_noise * 0.58 + turbine) * env_b * 0.68, sample_rate=sr)

    write_json_nobom(pack_root / "sounds" / "sound_definitions.json", {
        "format_version": "1.14.0",
        "sound_definitions": {
            "elytra.loop": {
                "category": "player",
                "sounds": [
                    {"name": "sounds/mifjpn_roll/elytra_slipstream", "volume": 0.78, "pitch": 1.0}
                ]
            },
            "firework.launch": {
                "category": "ambient",
                "sounds": [
                    {"name": "sounds/mifjpn_roll/booster_launch", "volume": 0.85, "pitch": 1.0},
                    {"name": "sounds/mifjpn_roll/booster_launch", "volume": 0.85, "pitch": 1.06}
                ]
            }
        }
    })


def build_pack_icon(pack_root: Path):
    res = 128
    yy, xx = np.meshgrid(np.linspace(-1.0, 1.0, res, dtype=np.float32), np.linspace(-1.0, 1.0, res, dtype=np.float32), indexing="ij")
    r = np.sqrt(xx * xx + yy * yy)
    ang = np.arctan2(yy, xx)
    n1 = fbm_2d(xx * 10.0 + 2.0, yy * 10.0 + 1.0, octaves=4, seed=919)

    sky = (
        np.array([0.05, 0.11, 0.24], np.float32) * (1.0 - np.clip((1.0 - yy) * 0.45, 0.0, 0.8))[..., None]
        + np.array([0.16, 0.48, 0.86], np.float32) * np.clip((1.0 - yy) * 0.5, 0.0, 1.0)[..., None]
    )
    spiral = (np.abs(r - 0.72) <= 0.055) & (np.sin(ang * 2.0 + r * 4.0) > -0.35)
    inner_spiral = (np.abs(r - 0.52) <= 0.035) & (np.cos(ang * 2.0 - r * 3.0) > 0.0)
    canvas = np.where((spiral | inner_spiral)[..., None], np.array([0.46, 0.96, 1.00], np.float32), sky)

    bx = xx * 0.88 - yy * 0.47
    by = xx * 0.47 + yy * 0.88
    abx = np.abs(bx)

    in_wing = (by >= (-0.28 + abx * 0.35)) & (by <= (-0.02 + abx * 0.62)) & (abx >= 0.06) & (abx <= 0.76)
    in_trim = in_wing & (by >= (-0.07 + abx * 0.62))
    in_fuselage = (abx <= 0.10) & (by >= -0.34) & (by <= 0.24)
    in_plume = (abx <= np.clip(0.11 - (by - 0.22) * 0.22, 0.01, 0.12)) & (by > 0.20) & (by <= 0.66)

    wing_c = np.array([0.24, 0.30, 0.40], np.float32) * (0.82 + 0.32 * n1[..., None])
    canvas = np.where(in_wing[..., None], np.clip(wing_c * (1.18 - abx[..., None] * 0.35), 0.0, 1.0), canvas)
    canvas = np.where(in_trim[..., None], np.array([0.32, 0.92, 1.00], np.float32), canvas)
    canvas = np.where(in_fuselage[..., None], np.array([0.78, 0.82, 0.88], np.float32), canvas)
    canvas = np.where(in_plume[..., None], np.array([1.00, 0.72, 0.22], np.float32), canvas)

    border = ((np.abs(xx) > 0.92) | (np.abs(yy) > 0.92)) & ((np.abs(xx) < 0.97) & (np.abs(yy) < 0.97))
    canvas = np.where(border[..., None], np.array([0.36, 0.92, 1.00], np.float32), canvas)

    u8 = np.concatenate([np.clip(np.rint(np.clip(canvas, 0.0, 1.0) * 255.0), 0, 255).astype(np.uint8), np.full((res, res, 1), 255, dtype=np.uint8)], axis=-1)
    Image.fromarray(u8).save(pack_root / "pack_icon.png", format="PNG", compress_level=5)