"""Check the delivered film against the frame 601 still in the Docker post service."""
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, '/workspace/docker')
from postprocess import FF, probe

base = Path(sys.argv[1])
film = base.with_suffix('.mp4')
info = probe(film)
print(info)
assert info == dict(size=[1920, 1080], fps='24', count=720, audio=0)

def sample(path, index):
    return subprocess.check_output(FF + [
        '-i', str(path), '-vf', f'select=eq(n\\,{index}),scale=480:270:flags=area',
        '-frames:v', '1', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'
    ])

still = sample(base.with_suffix('.png'), 0)
frame = sample(film, 600)
assert len(still) == len(frame) == 480 * 270 * 3
error = sum(abs(a-b) for a,b in zip(still,frame)) / len(still)
print(f'Frame 601 mean absolute RGB difference {error:.2f}/255')
assert error < 10

out = Path('renders') / base.parent.name
out.mkdir(exist_ok=True, parents=True)
for name,frames in [
    ('timeline', [1,72,133,161,193,241,265,287,300,311,321,414,485,601,664,720]),
    ('gesture', [300,311,321,601]),
]:
    selection = '+'.join(f'eq(n\\,{i-1})' for i in frames)
    grid = '4x4' if name == 'timeline' else '2x2'
    width = 384 if name == 'timeline' else 688
    subprocess.run(FF + [
        '-y', '-i', str(film), '-vf', f'select={selection},scale={width}:-2,tile={grid}',
        '-frames:v', '1', str(out / f'{name}.png')
    ], check=True)

