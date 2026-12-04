"""Split the v03 neutral PSD for body integration, retaining source RGBA."""

from hashlib import sha256
import importlib.util
from pathlib import Path
import struct
import subprocess
import sys

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "v03-full-body-draft"
PSD = SOURCE / "sumire-full-body-separation-draft.psd"
PNG = SOURCE / "sumire-full-body-front-draft.png"
WIDTH, HEIGHT = 1024, 1536
EXPECTED_PSD = "29d118f94f4a18c81d5d0b72e1067864faf005fde7c334cf66d02de69d534a7f"
EXPECTED_PNG = "e96d07a301a5fcd926b55b4202fdd08fd8bc912d77e9ba3159e754e4ddc1cc5e"

# Coordinates follow the visible chin, hair ends, vest armholes and hem.
# Left and right are anatomical. The head is a placement reference from v03.
REGIONS = [
    ("Head_reference", [(0, 0), (WIDTH, 0), (WIDTH, 330), (587, 330),
                        (557, 319), (541, 300), (538, 280), (512, 290),
                        (488, 280), (487, 301), (469, 321), (442, 331), (0, 330)]),
    ("Sleeve_R_visible", [(0, 330), (387, 330), (402, 341), (406, 375),
                          (413, 413), (419, 450), (421, 490), (406, 850), (0, 850)]),
    ("Sleeve_L_visible", [(636, 330), (WIDTH, 330), (WIDTH, 850), (618, 850),
                          (604, 490), (604, 452), (610, 409), (617, 365), (622, 341)]),
    ("Skirt_visible", [(315, 673), (386, 661), (421, 667), (468, 673), (510, 675),
                       (552, 673), (599, 667), (636, 659), (706, 673),
                       (706, 900), (315, 900)]),
]


def read_raw_layers(data):
    pos = 26
    for _ in range(2):
        pos += 4 + struct.unpack_from(">I", data, pos)[0]
    count = abs(struct.unpack_from(">h", data, pos + 8)[0])
    pos += 10
    records = []
    for _ in range(count):
        *bounds, channel_count = struct.unpack_from(">iiiiH", data, pos)
        pos += 18
        channels = []
        for expected in (0, 1, 2, -1):
            channel, length = struct.unpack_from(">hI", data, pos)
            if channel_count != 4 or channel != expected:
                raise ValueError("Unexpected PSD channel layout")
            channels.append(length)
            pos += 6
        pos += 12
        extra_length = struct.unpack_from(">I", data, pos)[0]
        extra = pos + 4
        pos = extra + extra_length
        for _ in range(2):
            extra += 4 + struct.unpack_from(">I", data, extra)[0]
        name = data[extra + 1:extra + 1 + data[extra]].decode("ascii")
        records.append((name, tuple(bounds), channels))
    layers = []
    for name, bounds, channels in records:
        top, left, bottom, right = bounds
        size = (bottom - top) * (right - left)
        pixels = bytearray(size * 4)
        for index, length in enumerate(channels):
            if data[pos:pos + 2] != b"\x00\x00" or length != size + 2:
                raise ValueError("Expected raw PSD channel")
            pixels[index::4] = data[pos + 2:pos + length]
            pos += length
        layers.append((name, bounds, pixels))
    return layers


def split_base(layer, inside):
    name, bounds, body = layer
    if name != "Head_torso_sleeves_skirt_base" or bounds != (0, 0, HEIGHT, WIDTH):
        raise ValueError("Unexpected v03 body layer")
    for name, polygon in REGIONS:
        left = min(x for x, _ in polygon)
        right = max(x for x, _ in polygon)
        top = min(y for _, y in polygon)
        bottom = max(y for _, y in polygon)
        pixels = bytearray((bottom - top) * (right - left) * 4)
        for y in range(top, bottom):
            for x in range(left, right):
                start = (y * WIDTH + x) * 4
                if body[start + 3] and inside(x + 0.5, y + 0.5, polygon):
                    offset = ((y - top) * (right - left) + x - left) * 4
                    pixels[offset:offset + 4] = body[start:start + 4]
                    body[start:start + 4] = bytes(4)
        yield name, (top, left, bottom, right), pixels
    yield "Torso_collar_neck_visible", bounds, body


def verify_layers(layers, neutral):
    merged = bytearray(len(neutral))
    for name, (top, left, bottom, right), pixels in layers:
        count = 0
        for index in range(3, len(pixels), 4):
            if not pixels[index]:
                continue
            y, x = divmod(index // 4, right - left)
            start = ((top + y) * WIDTH + left + x) * 4
            if merged[start + 3]:
                raise ValueError(f"Overlapping neutral pixels in {name}")
            merged[start:start + 4] = pixels[index - 3:index + 1]
            count += 1
        if count == 0:
            raise ValueError(f"Empty layer: {name}")
        print(f"{name}: {count} visible pixels")
    if merged != neutral:
        raise ValueError("Layer recomposition differs from v03 PNG")


def read_rgba(path):
    return subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path), "-frames:v", "1",
        "-pix_fmt", "rgba", "-f", "rawvideo", "-",
    ])


def main():
    source_bytes = PSD.read_bytes()
    if sha256(source_bytes).hexdigest() != EXPECTED_PSD or sha256(PNG.read_bytes()).hexdigest() != EXPECTED_PNG:
        raise ValueError("Unexpected v03 source revision")
    sys.dont_write_bytecode = True
    helper = HERE.parents[1] / "nagi/development/front-separation/build_draft.py"
    spec = importlib.util.spec_from_file_location("nagi_psd_writer", helper)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    neutral = read_rgba(PNG)
    layers = read_raw_layers(source_bytes)
    layers[-1:] = split_base(layers[-1], module.inside)
    verify_layers(layers, neutral)
    target = HERE / "sumire-full-body-integration.psd"
    module.write_psd(target, neutral, layers)
    if read_rgba(target) != neutral or read_raw_layers(target.read_bytes()) != layers:
        raise ValueError("Saved PSD differs from verified layers or neutral image")
    print(f"PSD SHA-256 {sha256(target.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
