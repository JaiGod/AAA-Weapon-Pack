
import subprocess, os, base64, time, json
BL = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
T = r"C:\Users\jaine\OneDrive\AAA-Weapon-Pack\tools"
def bg(args, log, wait=False):
    f = open(log, "w")
    p = subprocess.Popen([BL, "-b", "--factory-startup"] + args, stdout=f, stderr=subprocess.STDOUT, creationflags=0x08000000)
    if wait:
        p.wait(); f.close()
    return p
