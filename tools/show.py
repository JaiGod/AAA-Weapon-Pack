
import sys, os, base64, subprocess
BL = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
T = r"C:\Users\jaine\OneDrive\AAA-Weapon-Pack\tools"
def sheet(paths, cols=2, cw=800, name="sheet.jpg"):
    out = os.path.join(T, name)
    subprocess.run([BL, "-b", "--factory-startup", "-P", os.path.join(T, "sheet.py"), "--", out, str(cols), str(cw)] + paths, capture_output=True, creationflags=0x08000000)
    return base64.b64encode(open(out, "rb").read()).decode()
