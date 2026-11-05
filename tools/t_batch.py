import subprocess, sys, os
T = os.path.dirname(os.path.abspath(__file__))
BL = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
samples = sys.argv[1]
for name in sys.argv[2:]:
    with open(os.path.join(T, "t_%s.log" % name), "w") as log:
        subprocess.run([BL, "-b", "--factory-startup", "-P", os.path.join(T, "t_build.py"), "--", name, samples], stdout=log, stderr=subprocess.STDOUT, creationflags=0x08000000)
open(os.path.join(T, "t_batch.done"), "w").write(" ".join(sys.argv[2:]))
