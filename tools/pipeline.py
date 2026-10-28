
import subprocess, os, sys, time
BL = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
T = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(os.path.dirname(T), "blender")
W = ["assault_rifle", "shotgun", "minigun", "laser_rifle", "plasma_gun",
     "pistol", "smg", "sniper_rifle", "rocket_launcher", "combat_knife", "katana", "orbital_cannon"]
if os.environ.get("WPN"): W = os.environ["WPN"].split(",")
log = open(os.path.join(T, "pipeline.log"), "a")
def run(args):
    log.write("RUN %s\n" % " ".join(args[-4:])); log.flush()
    t = time.time()
    r = subprocess.run([BL, "-b", "--factory-startup"] + args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    keep = [l for l in r.stdout.splitlines() if any(k in l for k in ("RENDERED", "BOOLCHECK", "Error", "error", "Traceback", "STAT", "BAKED", "EXPORTED"))]
    log.write("\n".join(keep[-40:]) + "\n  took %.0fs rc=%d\n" % (time.time() - t, r.returncode)); log.flush()
stages = sys.argv[1:]
if "build" in stages:
    run(["-P", os.path.join(T, "build.py"), "--"] + W)
if "render" in stages:
    for w in W:
        run([os.path.join(B, w + ".blend"), "-P", os.path.join(T, "render_set.py"), "--", w])
if "group" in stages:
    run(["-P", os.path.join(T, "render_group.py"), "--"])
if "turntable" in stages:
    for w in W:
        run([os.path.join(B, w + ".blend"), "-P", os.path.join(T, "turntable.py"), "--", w])
if "export" in stages:
    for w in W:
        run([os.path.join(B, w + ".blend"), "-P", os.path.join(T, "export_game.py"), "--", w])
if "process" in stages:
    for w in W:
        run([os.path.join(B, w + ".blend"), "-P", os.path.join(T, "process.py"), "--", w])
log.write("PIPELINE DONE %s\n" % stages); log.flush()
