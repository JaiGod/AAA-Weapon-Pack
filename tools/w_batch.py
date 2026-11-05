
import subprocess, os, sys, time
B=sys.argv[1]; R=sys.argv[2]; T=os.path.join(R,"tools")
W=sys.argv[3].split(",")
done=os.path.join(T,"w_batch.done")
if os.path.exists(done): os.remove(done)
log=open(os.path.join(T,"w_batch.log"),"w")
for w in W:
    for step,args in (("anim",[os.path.join(T,"w_anim.py"),"--",w,"1"]),("export",[os.path.join(T,"w_export_rbx.py"),"--",w,"1024"])):
        t=time.time()
        r=subprocess.run([B,"-b",os.path.join(R,"blender",w+".blend"),"-P"]+args,capture_output=True,text=True,cwd=T)
        open(os.path.join(T,"w_%s_%s.log"%(step,w)),"w").write(r.stdout+"\n----\n"+r.stderr)
        ok=any(k in r.stdout for k in ("ANIM DONE","EXPORT DONE"))
        log.write("%s %s %s %ds\n"%(w,step,"OK" if ok else "FAIL",time.time()-t)); log.flush()
open(done,"w").write("ok")
