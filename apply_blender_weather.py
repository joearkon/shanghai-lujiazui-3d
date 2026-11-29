"""
Blender 5.3 Weather FX Helper for Shanghai Lujiazui 3-Towers (per blender-weather-fx skill):
Supports toggling Rain / Thunderstorm / Snow on shanghai_3towers_master.blend for Phase 2 Cycles movie renders!
Usage:
  & "D:\Program Files\blender\blender.exe" -b "D:\AI\gemini\shanghai_lujiazui_3towers\shanghai_3towers_master.blend" -P "D:\AI\gemini\shanghai_lujiazui_3towers\apply_blender_weather.py" -- --mode storm
"""
import argparse
import os
import subprocess
import sys

SKILL_DIR = r"C:\Users\Administrator\.agents\skills\blender-weather-fx\scripts"
RUN_IN_BLENDER = r"C:\Users\Administrator\.agents\skills\blender-core\scripts\run_in_blender.py"
BLEND_PATH = r"D:\AI\gemini\shanghai_lujiazui_3towers\shanghai_3towers_master.blend"

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["clear", "rain", "storm", "snow"], default="rain")
    args = parser.parse_args()

    env = os.environ.copy()
    env["BLENDER_EXE"] = r"D:\Program Files\blender\blender.exe"

    cmds = []
    if args.mode in ("rain", "storm"):
        intensity = "heavy" if args.mode == "storm" else "moderate"
        cmds.append([
            sys.executable, RUN_IN_BLENDER, "--blend", BLEND_PATH, "--save",
            os.path.join(SKILL_DIR, "precipitation.py"), "--",
            "--type", "rain", "--intensity", intensity, "--wind", "3.5", "-1.5",
            "--ground", "Env_PudongPuxiLand", "OSM_Roads_MajorGlow",
        ])
        cmds.append([
            sys.executable, RUN_IN_BLENDER, "--blend", BLEND_PATH, "--save",
            os.path.join(SKILL_DIR, "surface_weather.py"), "--",
            "--objects", "OSM_Roads_MajorGlow", "SH_PlazaBase", "SWFC_PlazaBase", "JinMao_PlazaBase",
            "--wetness", "0.75", "--puddles", "0.35", "--ripples", "1",
        ])
        if args.mode == "storm":
            cmds.append([
                sys.executable, RUN_IN_BLENDER, "--blend", BLEND_PATH, "--save",
                os.path.join(SKILL_DIR, "lightning.py"), "--",
                "--flashes", "3", "--strokes", "3",
            ])
    elif args.mode == "snow":
        cmds.append([
            sys.executable, RUN_IN_BLENDER, "--blend", BLEND_PATH, "--save",
            os.path.join(SKILL_DIR, "precipitation.py"), "--",
            "--type", "snow", "--intensity", "moderate", "--wind", "1.5", "-0.6",
            "--ground", "Env_PudongPuxiLand",
        ])
    else:
        cmds.append([
            sys.executable, RUN_IN_BLENDER, "--blend", BLEND_PATH, "--save",
            os.path.join(SKILL_DIR, "surface_weather.py"), "--",
            "--objects", "OSM_Roads_MajorGlow", "SH_PlazaBase", "SWFC_PlazaBase", "JinMao_PlazaBase",
            "--remove",
        ])

    for c in cmds:
        print("Running:", " ".join(c))
        subprocess.run(c, env=env, check=True)
    print(f"Applied Blender 5.3 weather FX mode: {args.mode}")

if __name__ == "__main__":
    main()
