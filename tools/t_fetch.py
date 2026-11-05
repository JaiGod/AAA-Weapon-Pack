import urllib.request, os, sys
T = os.path.dirname(os.path.abspath(__file__))
sha = sys.argv[1]
for f in sys.argv[2:]:
    d = urllib.request.urlopen("https://raw.githubusercontent.com/jaineil32624/AAA-Weapon-Pack/%s/tools/%s" % (sha, f), timeout=20).read()
    open(os.path.join(T, f), "wb").write(d)
print("fetched", sys.argv[2:])
