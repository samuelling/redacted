# The released files' text, as the open data set has it (CC BY 4.0). Words only: no pictures, no videos.
from huggingface_hub import HfFileSystem
import pathlib
fs = HfFileSystem(); out = pathlib.Path('/home/claude/work/text')
for f in sorted(fs.glob('datasets/kabasshouse/epstein-data/data/documents/*.parquet')):
    o = out / f.split('/')[-1]
    if o.exists() and o.stat().st_size == fs.info(f)['size']: continue
    fs.get(f, str(o)); print(o.name, o.stat().st_size // 1000000, 'MB', flush=True)
