import sys; sys.argv=["x","none"]
import shots,subprocess
open("list.txt","w").write("".join(f"file 'seg/{o[0]}.mp4'\n" for o in shots.OUT))
