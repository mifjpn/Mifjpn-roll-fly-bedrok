import uuid
import time
import shutil
import zipfile
from pathlib import Path

from roll_solver import write_json_nobom
from roll_assets import (
    build_barrel_roll_flight_animations,
    build_aero_elytra_and_rocket_3d_pbr,
    build_procedural_jetstream_wind_and_booster_audio,
    build_pack_icon,
)

BASE_DIR = Path.cwd()
PACK_DIR = BASE_DIR / "Mifjpn-Roll-Fly-Bedrock"
MCPACK_PATH = BASE_DIR / "Mifjpn-Roll-Fly-Bedrock.mcpack"


def package_mcpack(src_dir: Path, mcpack_path: Path):
    if mcpack_path.exists():
        mcpack_path.unlink()
    with zipfile.ZipFile(mcpack_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for fp in sorted(src_dir.rglob("*")):
            if fp.is_file():
                zf.write(fp, fp.relative_to(src_dir).as_posix())


def main():
    t0 = time.perf_counter()
    if PACK_DIR.exists():
        shutil.rmtree(PACK_DIR)
    PACK_DIR.mkdir(parents=True, exist_ok=True)

    print("[1/4] Generating F5 Chase-View Barrel Roll & Coordinated Banking Molang Kinetics (Mouse-Wheel Slot Toggle ON/OFF)...")
    build_barrel_roll_flight_animations(PACK_DIR)

    print("[2/4] Synthesizing 256x128 Aero-Titanium Elytra PBR + 3D Gyro-Ring Booster Rocket Attachable...")
    build_aero_elytra_and_rocket_3d_pbr(PACK_DIR)

    print("[3/4] Synthesizing seamless FFT Jetstream Slipstream Wind & Afterburner Booster WAV Audio...")
    build_procedural_jetstream_wind_and_booster_audio(PACK_DIR)
    build_pack_icon(PACK_DIR)

    print("[4/4] Writing manifest.json (min_engine_version: [1, 26, 0]) & packaging Mifjpn-Roll-Fly-Bedrock.mcpack...")
    write_json_nobom(PACK_DIR / "manifest.json", {
        "format_version": 2,
        "header": {
            "name": "Mifjpn Elytra Barrel Roll & Aero PBR (Bedrock)",
            "description": "F5 Chase-View Elytra Barrel Roll & Banking (Mouse-Wheel Hotbar Toggle ON/OFF), 256x128 Aero-Wing PBR & 3D Gyro Rocket for Bedrock 26.0+",
            "uuid": str(uuid.uuid5(uuid.NAMESPACE_DNS, "mifjpn.roll.fly.bedrock.pbr.header.v1")),
            "version": [1, 0, 0],
            "min_engine_version": [1, 26, 0]
        },
        "modules": [{
            "type": "resources",
            "uuid": str(uuid.uuid5(uuid.NAMESPACE_DNS, "mifjpn.roll.fly.bedrock.pbr.module.v1")),
            "version": [1, 0, 0]
        }],
        "capabilities": ["pbr"]
    })

    package_mcpack(PACK_DIR, MCPACK_PATH)
    elapsed = time.perf_counter() - t0
    print(f"[OK] Built {PACK_DIR.name} in {elapsed:.2f}s -> {MCPACK_PATH.name} ({MCPACK_PATH.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()