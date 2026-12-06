"""Lossless tiled-on-disk copies: the game only reads nearby 128/256-pixel tiles."""
import pathlib, json, hashlib, numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCE = ROOT / '数据' / 'NASA源数据'
DEST = ROOT / '数据' / '派生'
DEST.mkdir(parents=True, exist_ok=True)
Image.MAX_IMAGE_PIXELS = None
manifest = {'radius_m': 1737400.0, 'height_scale_m': 0.5, 'height_offset_m': -10000.0,
            'credit': "NASA's Scientific Visualization Studio / LRO LOLA / LROC",
            'source_page': 'https://svs.gsfc.nasa.gov/4720/'}

for kind, name, tile in [('height', 'ldem_64_uint.tif', 128), ('color', 'lroc_color_poles.tif', 256)]:
    path = SOURCE / name
    image = Image.open(path)
    print('TIFF', name, image.size, image.mode, 'compression=', image.tag_v2.get(259), flush=True)
    data = np.array(image)
    if kind == 'color' and data.shape[-1] == 4:
        print('COLOR alpha range', int(data[:,:,3].min()), int(data[:,:,3].max()), flush=True)
        # Preserve every RGB sample; alpha is not used for opaque lunar ground.
        data = np.ascontiguousarray(data[:,:,:3])
    if kind == 'height':
        assert data.dtype == np.uint16 and data.shape == (11520, 23040), (data.dtype, data.shape)
        data = data.astype('<u2', copy=False)
    else:
        assert data.dtype == np.uint8 and data.shape == (13680, 27360, 3), (data.dtype, data.shape)
    height, width = data.shape[:2]
    columns, rows = (width+tile-1)//tile, (height+tile-1)//tile
    output = DEST / f'{kind}.bin'
    with output.open('wb') as stream:
        for ty in range(rows):
            for tx in range(columns):
                block = data[ty*tile:min((ty+1)*tile,height), tx*tile:min((tx+1)*tile,width)]
                padding = [(0, tile-block.shape[0]), (0, tile-block.shape[1])]
                if kind == 'color': padding.append((0,0))
                if block.shape[:2] != (tile,tile): block = np.pad(block, padding, mode='edge')
                stream.write(block.tobytes())
            if ty % 10 == 0: print(f'PACK {kind} {ty+1}/{rows}', flush=True)
    channels = 2 if kind == 'height' else 3
    # Compare independently chosen source pixels against random seeks in packed data.
    rng = np.random.default_rng(4720)
    with output.open('rb') as stream:
        for _ in range(1000):
            x, y = int(rng.integers(width)), int(rng.integers(height))
            offset = ((y//tile*columns+x//tile)*tile*tile+(y%tile)*tile+x%tile)*channels
            stream.seek(offset)
            actual = stream.read(channels)
            expected = int(data[y,x]).to_bytes(2, 'little') if kind == 'height' else data[y,x].tobytes()
            assert actual == expected, (kind,x,y)
    manifest[kind] = {'width':width,'height':height,'tile_size':tile,'columns':columns,'rows':rows,
                      'bytes_per_pixel':channels,'source_file':name,'source_dimensions':[width,height],
                      'source_sha256':hashlib.file_digest(path.open('rb'),'sha256').hexdigest(),
                      'pack_bytes':output.stat().st_size}
    print(f'PACK_VERIFIED {kind}: 1000 source samples match; {output.stat().st_size} bytes', flush=True)
    del data

(DEST / 'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
print('PREPARE_COMPLETE (full resolution retained, no decimation)', flush=True)
