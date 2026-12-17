"""Build the editable Vestvik rally in Blender 5.2 LTS."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
from kit import t
from course import course,gate,finish
from harbour import room,harbour
from motion import animate,cameras

course()
gate()
finish()
room()
harbour()
animate()
cameras()
t.finish(HERE.parents[1]/"scenes"/HERE.name/(HERE.name+"-generated.blend"),
         hero=1501,end=2160,size=(3840,2160),samples=32,fps=60)

