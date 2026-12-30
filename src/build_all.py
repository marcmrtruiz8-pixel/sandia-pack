"""Builds both packs: python build_all.py"""
import os, shutil, sys, build, fx

def pack(out, effects, prefix, evil):
    build.EVIL = evil
    shutil.rmtree(out, ignore_errors=True)
    for f in effects:
        d = f"{out}/{f['group']}"; os.makedirs(d, exist_ok=True)
        with open(f"{d}/{prefix} {f['name']}.amxd", "wb") as h: h.write(build.amxd(build.patch(f)))
    print(out, len(effects))

if __name__ == "__main__":
    import evil
    out = sys.argv[1] if len(sys.argv) > 1 else ".."
    pack(f"{out}/Sandia Pack", fx.FX, "Sandía", False)
    pack(f"{out}/Evil Sandia Pack", evil.EV, "Evil Sandía", True)
