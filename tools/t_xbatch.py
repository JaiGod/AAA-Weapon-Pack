import subprocess, sys, os
T = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(T)
BL = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
tex = sys.argv[1]
for name in sys.argv[2:]:
    with open(os.path.join(T, "x_%s.log" % name), "w") as log:
        subprocess.run([BL, "-b", os.path.join(R, "blender", "towers", name + ".blend"), "-P", os.path.join(T, "t_export_rbx.py"), "--", name, tex], stdout=log, stderr=subprocess.STDOUT, creationflags=0x08000000)
open(os.path.join(T, "x_batch.done"), "w").write(" ".join(sys.argv[2:]))
