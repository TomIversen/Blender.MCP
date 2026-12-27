"""Compare frame one with the still and export a review sheet in Docker."""
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, '/workspace/docker')
from postprocess import FF, probe

base = Path(sys.argv[1])
movie = base.with_suffix('.mp4')
still = base.with_suffix('.png')
info = probe(movie)
print(info)
assert info['size'] == [960,540] and info['count'] == 288 and info['fps'] == '24'

def first_frame(path):
    return subprocess.check_output(FF + [
        '-i', str(path), '-vf', 'scale=480:270:flags=area', '-frames:v', '1',
        '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'
    ])

a,b = first_frame(still),first_frame(movie)
assert len(a) == len(b) == 480*270*3
error = sum(abs(x-y) for x,y in zip(a,b))/len(a)
print(f'Opening frame mean absolute RGB difference: {error:.2f}/255')
assert error < 10
output = Path('renders/enterprise-review')
output.mkdir(exist_ok=True, parents=True)
frames = [1,36,58,75,96,120,144,168,192,216,252,288]
selection = '+'.join(f'eq(n\\,{i-1})' for i in frames)
subprocess.run(FF + [
    '-y', '-i', str(movie), '-vf', f'select={selection},scale=416:234,tile=3x4',
    '-frames:v', '1', str(output / (base.name+'-sheet.png'))
], check=True)
