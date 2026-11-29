#!/usr/bin/env python3
"""Render the Kurumi v03 front study from the v02 Cubism model and v03 art."""
import argparse
import ctypes as ct
import json
import subprocess
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1] / "v02" / "runtime"
ART = HERE.parent / "verification" / "lid-mouth-study.json"
DEFAULT_CORE = Path("/Applications/Live2D Cubism 5.3/res/libLive2DCubismCoreJNI.dylib")
EYES = {"L": "ParamEyeLOpen", "R": "ParamEyeROpen"}
MOUTH = "ParamMouthOpenY"
OPEN_DEFAULT = {**dict.fromkeys(EYES.values(), 1.0), MOUTH: 0.0}
FEATURES = {
    name
    for side in EYES
    for name in (f"EyeOpen_{side}", f"EyeClosed_{side}")
} | {"MouthOpen", "MouthClosed"}


@dataclass
class Patch:
    position: tuple[int, int]
    image: Image.Image


def aligned_buffer(size, alignment):
    buffer = ct.create_string_buffer(size + alignment - 1)
    address = (ct.addressof(buffer) + alignment - 1) & -alignment
    return buffer, address


class FrontModel:
    def __init__(self, library):
        self.library = ct.CDLL(str(library))
        settings = json.loads((BASE / "kurumi-v02-front.model3.json").read_text())
        references = settings["FileReferences"]
        data = (BASE / references["Moc"]).read_bytes()
        ptr, uint = ct.c_void_p, ct.c_uint32
        self.moc_memory, address = aligned_buffer(len(data), 64)
        ct.memmove(address, data, len(data))
        if not self.api("HasMocConsistency", ct.c_int, ptr, uint)(address, len(data)):
            raise ValueError("Cubism Core rejected the MOC3.")
        moc = self.api("ReviveMocInPlace", ptr, ptr, uint)(address, len(data))
        if not moc:
            raise ValueError("Cubism Core could not load the MOC3.")
        size = self.api("GetSizeofModel", uint, ptr)(moc)
        self.model_memory, address = aligned_buffer(size, 16)
        self.model = self.api("InitializeModelInPlace", ptr, ptr, ptr, uint)(moc, address, size)
        if not self.model:
            raise ValueError("Cubism Core could not initialize the model.")
        self.update = self.api("UpdateModel", None, ptr)

        self.draw_count = self.get("GetDrawableCount", ct.c_int)
        drawable_ids = self.get("GetDrawableIds", ct.POINTER(ct.c_char_p))
        self.ids = [drawable_ids[i].decode() for i in range(self.draw_count)]
        param_ids = self.get("GetParameterIds", ct.POINTER(ct.c_char_p))
        self.param_index = {
            param_ids[i].decode(): i for i in range(self.get("GetParameterCount", ct.c_int))
        }
        self.params = self.get("GetParameterValues", ct.POINTER(ct.c_float))
        self.opacities = self.get("GetDrawableOpacities", ct.POINTER(ct.c_float))
        self.positions = self.get("GetDrawableVertexPositions", ct.POINTER(ct.POINTER(ct.c_float)))
        self.uv = self.get("GetDrawableVertexUvs", ct.POINTER(ct.POINTER(ct.c_float)))
        self.vertices = self.get("GetDrawableVertexCounts", ct.POINTER(ct.c_int))
        self.index_count = self.get("GetDrawableIndexCounts", ct.POINTER(ct.c_int))
        self.indices = self.get("GetDrawableIndices", ct.POINTER(ct.POINTER(ct.c_ushort)))
        self.orders = self.get("GetRenderOrders", ct.POINTER(ct.c_int))
        canvas_size, origin, unit = (ct.c_float * 2)(), (ct.c_float * 2)(), ct.c_float()
        self.api("ReadCanvasInfo", None, ptr, ct.POINTER(ct.c_float),
                 ct.POINTER(ct.c_float), ct.POINTER(ct.c_float))(
                     self.model, canvas_size, origin, ct.byref(unit))
        self.size = tuple(round(x) for x in canvas_size)
        self.origin = np.array(origin[:])
        self.unit = unit.value
        self.atlas = np.asarray(Image.open(BASE / references["Textures"][0]).convert("RGBA"))
        self.eye_paths = json.loads(ART.read_text())["eye_bezier_template_pixels"]
        self.set_pose(OPEN_DEFAULT)
        self.base_positions = [self.geometry(i) for i in range(self.draw_count)]
        self.base_patches = [self.rasterize(i, point) for i, point in enumerate(self.base_positions)]

    def api(self, name, result, *arguments):
        function = getattr(self.library, "csm" + name)
        function.restype = result
        function.argtypes = list(arguments)
        return function

    def get(self, name, result):
        return self.api(name, result, ct.c_void_p)(self.model)

    def set_pose(self, values):
        for key, value in values.items():
            self.params[self.param_index[key]] = value
        self.update(self.model)

    def geometry(self, index):
        return tuple(self.positions[index][:self.vertices[index] * 2])

    def rasterize(self, index, geometry):
        point = np.asarray(geometry, np.float32).reshape(-1, 2)
        point = point * [self.unit, -self.unit] + self.origin
        uv = np.array(self.uv[index][:len(geometry)], np.float32).reshape(-1, 2)
        uv[:, 1] = 1 - uv[:, 1]
        uv = uv * np.array(self.atlas.shape[1::-1], np.float32) - 0.5
        lower = np.maximum(np.floor(point.min(axis=0)).astype(int) - 2, 0)
        upper = np.minimum(np.ceil(point.max(axis=0)).astype(int) + 2, self.size)
        width, height = tuple(int(v) for v in upper - lower)
        if min(width, height) < 1:
            return Patch((0, 0), Image.new("RGBA", (1, 1)))
        mesh = np.zeros((height, width, 4), dtype=np.uint8)
        for offset in range(0, self.index_count[index], 3):
            tri = self.indices[index][offset:offset + 3]
            dst = np.float32(point[tri] - lower)
            affine = cv2.getAffineTransform(np.float32(uv[tri]), dst)
            image = cv2.warpAffine(self.atlas, affine, (width, height))
            matte = np.zeros((height, width), dtype=np.uint8)
            cv2.fillConvexPoly(matte, np.int32(np.round(dst * 256)), 1, shift=8)
            mesh[matte != 0] = image[matte != 0]
        return Patch(tuple(lower), Image.fromarray(mesh))

    def render(self, left, right, mouth, *, native=False):
        eyes = {"L": left, "R": right}
        self.set_pose({EYES[side]: value for side, value in eyes.items()} | {MOUTH: mouth})
        frame = Image.new("RGBA", self.size)
        for index in sorted(range(self.draw_count), key=lambda i: self.orders[i]):
            name = self.ids[index]
            if not native and name in FEATURES:
                if name.startswith("Eye") and 0 < eyes[name[-1]] < 1:
                    if name.startswith("EyeOpen"):
                        patch = eye_patch(self.base_patches[index], self.eye_paths[name[-1]], eyes[name[-1]])
                        frame.alpha_composite(patch.image, patch.position)
                    continue
                if name.startswith("Mouth") and 0 < mouth < 1:
                    if name == "MouthOpen":
                        patch = mouth_patch(mouth)
                        frame.alpha_composite(patch.image, patch.position)
                    continue
            opacity = self.opacities[index]
            if opacity == 0:
                continue
            geometry = self.geometry(index)
            patch = (self.base_patches[index] if geometry == self.base_positions[index]
                     else self.rasterize(index, geometry))
            image = patch.image
            if opacity < 1:
                image = image.copy()
                image.putalpha(image.getchannel("A").point(lambda value: round(value * opacity)))
            frame.alpha_composite(image, patch.position)
        return frame


def bezier(points):
    a, b, c, d = np.asarray(points).reshape(4, 2)
    t = np.linspace(0, 1, 49)[:, None]
    return (1 - t)**3 * a + 3 * (1 - t)**2 * t * b + 3 * (1 - t) * t**2 * c + t**3 * d


def pixels(points, origin, scale):
    return np.rint((points - origin) * scale).astype(np.int32)


def eye_patch(source, spec, opening):
    closed = np.array(spec["closed_top"])
    upper = bezier(closed + opening * (np.array(spec["open_top"]) - closed))
    lower = bezier(closed + opening * (np.array(spec["lower_interior"]) - closed))
    shape = np.concatenate((upper, lower[::-1]))
    box = source.image.size
    samples = 4
    size = (box[1] * samples, box[0] * samples)
    matte = np.zeros(size, np.uint8)
    cv2.fillPoly(matte, [pixels(shape, source.position, samples)], 255)
    a = cv2.resize(matte, box, interpolation=cv2.INTER_AREA).astype(np.uint16)
    eye = source.image.copy()
    alpha = np.asarray(eye.getchannel("A"), dtype=np.uint16)
    eye.putalpha(Image.fromarray(np.uint8((a * alpha + 127) // 255)))
    lash = np.zeros(size, np.uint8)
    cv2.polylines(lash, [pixels(upper, source.position, samples)], False, 255,
                  round((4.5 + 3 * opening) * samples), cv2.LINE_AA)
    line = Image.new("RGBA", box, "#37211d")
    line.putalpha(Image.fromarray(cv2.resize(lash, box, interpolation=cv2.INTER_AREA)))
    eye.alpha_composite(line)
    return Patch(source.position, eye)


def mouth_patch(opening):
    origin = (489, 622)
    width, height, samples = 125, 87, 4
    upper = bezier((509, 649, 536, 663 - 15 * opening, 566, 654 - 10 * opening, 594, 634))
    lower = bezier((509, 649, 534, 662 + 36 * opening, 576, 648 + 36 * opening, 594, 634))
    shape = pixels(np.concatenate((upper, lower[::-1])), origin, samples)
    fill = np.zeros((height * samples, width * samples), np.uint8)
    cv2.fillPoly(fill, [shape], 255)
    image = np.zeros((*fill.shape, 4), np.uint8)
    cv2.polylines(image, [shape], True, (104, 58, 50, 255), round(2.6 * samples))
    interior = np.zeros_like(image)
    interior[:] = (117, 45, 42, 255)
    # The teeth and tongue stay inside the same stretched lip contour.
    teeth_edge = bezier((509, 652, 537, 669 - 8 * opening, 568, 649 - 4 * opening, 594, 640))
    top = pixels(np.concatenate((upper - [0, 6], teeth_edge[::-1])), origin, samples)
    cv2.fillPoly(interior, [top], (255, 246, 232, 255))
    tongue_center = tuple(pixels(np.array((555, 662 + 15 * opening)), origin, samples))
    cv2.ellipse(interior, tongue_center, (28 * samples, round((3 + 7 * opening) * samples)),
                0, 0, 360, (237, 155, 141, 255), -1)
    image[fill != 0] = interior[fill != 0]
    return Patch(origin, Image.fromarray(image).resize((width, height), Image.Resampling.LANCZOS))


def motion_samples(name):
    path = BASE / "motions" / f"front-{name}.motion3.json"
    motion = json.loads(path.read_text())
    fps = motion["Meta"]["Fps"]
    times = np.arange(round(fps * motion["Meta"]["Duration"])) / fps
    curves = {}
    for curve in motion["Curves"]:
        raw = curve["Segments"]
        if (len(raw) - 2) % 3 or any(kind != 0 for kind in raw[2::3]):
            raise ValueError(f"Expected linear Cubism segments in {path.name}.")
        key_times = np.array([raw[0], *raw[3::3]])
        frame_times = np.rint(key_times * fps) / fps
        # The source JSON rounds frame times to six decimal places.
        on_frame = np.abs(key_times - frame_times) <= 0.0000005
        key_times[on_frame] = frame_times[on_frame]
        curves[curve["Id"]] = np.interp(times, key_times, [raw[1], *raw[4::3]])
    return fps, curves[EYES["L"]], curves[EYES["R"]], curves[MOUTH]


def encode_motion(model, name, output, audio):
    fps, left, right, mouth = motion_samples(name)
    if audio and name != "speech":
        raise ValueError("The narration track is timed for the speech motion.")
    width, model_height = 720, round(720 * model.size[1] / model.size[0])
    model_height += model_height % 2
    height = model_height + (36 if audio else 0)
    background = Image.new("RGB", (width, height), "#f4eee5")
    if audio:
        font = ImageFont.truetype("/System/Library/Fonts/ヒラギノ角ゴシック W4.ttc", 16)
        ImageDraw.Draw(background).text((width // 2, model_height + 18), "VOICEVOX:四国めたん",
                                         anchor="mm", fill="#392a25", font=font)
    command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-y",
               "-f", "rawvideo", "-pixel_format", "rgb24", "-video_size", f"{width}x{height}",
               "-framerate", str(fps), "-i", "pipe:0"]
    if audio:
        command.extend(["-i", str(audio), "-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac", "-b:a", "128k",
                        "-metadata", "comment=VOICEVOX:四国めたん"])
    temporary = output.with_name(f".{output.stem}.tmp.mp4")
    command.extend(["-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p",
                    "-movflags", "+faststart", str(temporary)])
    try:
        with subprocess.Popen(command, stdin=subprocess.PIPE) as ffmpeg:
            for values in zip(left, right, mouth):
                pose = model.render(*values).resize((width, model_height), Image.Resampling.LANCZOS)
                frame = background.copy()
                frame.paste(pose, (0, 0), pose)
                ffmpeg.stdin.write(frame.tobytes())
            ffmpeg.stdin.close()
            if ffmpeg.wait():
                raise RuntimeError("ffmpeg failed.")
        temporary.replace(output)
    finally:
        temporary.unlink(missing_ok=True)


def opening(text):
    value = float(text)
    if not 0 <= value <= 1:
        raise argparse.ArgumentTypeError("Use a value between 0 and 1.")
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core", type=Path, default=DEFAULT_CORE)
    parser.add_argument("--left", type=opening, default=1.0)
    parser.add_argument("--right", type=opening, default=1.0)
    parser.add_argument("--mouth", type=opening, default=0.0)
    parser.add_argument("--motion", choices=("controls", "speech"))
    parser.add_argument("--audio", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.audio and args.motion != "speech":
        parser.error("--audio requires --motion speech.")
    if args.motion and args.output.suffix.lower() != ".mp4":
        parser.error("A motion output must be an MP4 file.")
    model = FrontModel(args.core)
    if args.motion:
        encode_motion(model, args.motion, args.output, args.audio)
    else:
        model.render(args.left, args.right, args.mouth).save(args.output)


if __name__ == "__main__":
    main()
