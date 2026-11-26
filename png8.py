"""Local, metadata-free PNG-8 conversion with exact alpha verification."""
from pathlib import Path
from collections import Counter, defaultdict
import hashlib
import json
import os
import struct
import tempfile
import zlib
from PIL import Image

VERSION = '1.4.0'

def chunks(path):
    data = Path(path).read_bytes()
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('Not a PNG file')
    result = []
    pos = 8
    while pos < len(data):
        if pos + 12 > len(data):
            raise ValueError('Truncated PNG')
        size = struct.unpack('>I', data[pos:pos+4])[0]
        tag = data[pos+4:pos+8]
        payload = data[pos+8:pos+8+size]
        end = pos + size + 12
        if end > len(data) or zlib.crc32(tag + payload) & 0xffffffff != struct.unpack('>I', data[end-4:end])[0]:
            raise ValueError('Invalid PNG chunk')
        result.append((tag.decode('ascii'), payload))
        pos = end
        if tag == b'IEND':
            if pos != len(data):
                raise ValueError('Unexpected data after PNG')
            break
    if not result or result[-1][0] != 'IEND':
        raise ValueError('Missing PNG end')
    return result

def indexed(rgba):
    """Keep exact colors when possible; otherwise quantize RGB per alpha level."""
    raw = rgba.tobytes()
    pixels = list(zip(raw[0::4], raw[1::4], raw[2::4], raw[3::4]))
    unique = dict.fromkeys(pixels)
    if len(unique) <= 256:
        palette = list(unique)
        lookup = {pixel: i for i, pixel in enumerate(palette)}
        indices = bytes(lookup[p] for p in pixels)
    else:
        groups = defaultdict(Counter)
        for r, g, b, a in pixels:
            groups[a][(r, g, b)] += 1
        # One palette slot for every alpha value, then distribute remaining slots.
        allocation = {a: 1 for a in groups}
        while sum(allocation.values()) < 256:
            candidates = [a for a in groups if allocation[a] < len(groups[a]) and a != 0]
            if not candidates:
                break
            a = max(candidates, key=lambda a: (sum(groups[a].values()) * a / 255) ** .5 / allocation[a])
            allocation[a] += 1
        palette, lookup = [], {}
        for a, colors in sorted(groups.items()):
            color_list = list(colors)
            count = allocation[a]
            if len(color_list) <= count:
                for rgb in color_list:
                    lookup[(*rgb, a)] = len(palette)
                    palette.append((*rgb, a))
            else:
                sample = Image.new('RGB', (sum(colors.values()), 1))
                sample.putdata([rgb for rgb, n in colors.items() for _ in range(n)])
                quantized = sample.quantize(colors=count, method=Image.Quantize.MEDIANCUT)
                pal = quantized.getpalette()
                color_image = Image.new('RGB', (len(color_list), 1))
                color_image.putdata(color_list)
                mapped = color_image.quantize(palette=quantized, dither=Image.Dither.NONE).tobytes()
                used = sorted(set(mapped))
                remap = {}
                for i in used:
                    remap[i] = len(palette)
                    palette.append((*pal[i*3:i*3+3], a))
                for rgb, i in zip(color_list, mapped):
                    lookup[(*rgb, a)] = remap[i]
        indices = bytes(lookup[p] for p in pixels)
    output = Image.frombytes('P', rgba.size, indices)
    rgb_palette = [v for p in palette for v in p[:3]]
    output.putpalette(rgb_palette + [0] * (768 - len(rgb_palette)))
    output.info['transparency'] = bytes(p[3] for p in palette)
    return output

def convert(source, destination, overwrite_original=False):
    source, destination = Path(source).resolve(), Path(destination).resolve()
    if overwrite_original and source != destination:
        raise ValueError('Overwrite mode must target the original file.')
    if source == destination and not overwrite_original:
        raise ValueError('Choose a different output folder; originals are preserved.')
    if destination.exists() and not overwrite_original:
        raise FileExistsError(f'Output already exists: {destination.name}')
    original_bytes = source.read_bytes()
    with Image.open(source) as image:
        if image.format != 'PNG':
            raise ValueError('Only PNG inputs are supported')
        if getattr(image, 'n_frames', 1) != 1:
            raise ValueError('Animated PNG is not supported')
        rgba = image.convert('RGBA')
    encoded = indexed(rgba)
    result_rgba = encoded.convert('RGBA')
    before, after = rgba.tobytes(), result_rgba.tobytes()
    if before[3::4] != after[3::4]:
        raise ValueError('Transparency verification failed')
    weighted_error = 0
    weight = 0
    for i in range(0, len(before), 4):
        a = before[i+3]
        weight += a * 3
        weighted_error += a * sum(abs(before[i+j] - after[i+j]) for j in range(3))
    error = weighted_error / weight if weight else 0
    destination.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix='.png8-', suffix='.png', dir=destination.parent)
    os.close(fd)
    try:
        encoded.save(temporary, format='PNG', bits=8, optimize=True)
        parts = chunks(temporary)
        if any(tag not in {'IHDR', 'PLTE', 'tRNS', 'IDAT', 'IEND'} for tag, _ in parts):
            raise ValueError('Unexpected metadata in output')
        header = parts[0][1]
        if header[8:10] != bytes([8, 3]):
            raise ValueError('Output is not indexed PNG-8')
        with Image.open(temporary) as saved:
            saved.load()
            if saved.size != rgba.size or saved.convert('RGBA').tobytes()[3::4] != before[3::4]:
                raise ValueError('Saved transparency verification failed')
        if overwrite_original:
            if source.read_bytes() != original_bytes:
                raise ValueError('Original changed during conversion; not overwritten.')
            os.replace(temporary, destination)
        else:
            # Exclusive creation prevents silently overwriting another output.
            with open(destination, 'xb') as target:
                try:
                    target.write(Path(temporary).read_bytes())
                except BaseException:
                    target.close()
                    destination.unlink(missing_ok=True)
                    raise
        return {'source': str(source), 'output': str(destination), 'status': 'converted',
                'overwritten': overwrite_original,
                'size': list(rgba.size), 'alpha_exact': True, 'color_error': round(error, 4),
                'rgba_exact': before == after, 'chunks': [t for t, _ in parts],
                'source_sha256': hashlib.sha256(original_bytes).hexdigest(),
                'output_sha256': hashlib.sha256(destination.read_bytes()).hexdigest()}
    finally:
        Path(temporary).unlink(missing_ok=True)

def batch(files, output=None, progress=None, overwrite_original=False):
    files = list(dict.fromkeys(str(Path(p).resolve()) for p in files))
    if not files:
        raise ValueError('Select at least one file.')
    output = Path(files[0]).parent if overwrite_original else Path(output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    names = Counter(Path(p).name.casefold() for p in files)
    results = []
    for source in files:
        try:
            if not overwrite_original and names[Path(source).name.casefold()] > 1:
                raise ValueError('Duplicate filename in selection; convert to separate folders.')
            result = convert(source, Path(source) if overwrite_original else output / Path(source).name,
                             overwrite_original=overwrite_original)
        except Exception as exc:
            result = {'source': str(source), 'status': 'failed', 'error': str(exc)}
        results.append(result)
        if progress:
            progress(result)
    fd, report = tempfile.mkstemp(prefix='png8-report-', suffix='.json', dir=output)
    with os.fdopen(fd, 'w', encoding='utf-8') as stream:
        json.dump({'version': VERSION, 'files': results}, stream, indent=2)
    return results, report

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('files', nargs='+', type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--output', type=Path)
    mode.add_argument('--overwrite-originals', action='store_true')
    args = parser.parse_args()
    results, report = batch(args.files, args.output, lambda r: print(json.dumps(r)),
                            overwrite_original=args.overwrite_originals)
    print('Report:', report)
    raise SystemExit(int(any(r['status'] == 'failed' for r in results)))
