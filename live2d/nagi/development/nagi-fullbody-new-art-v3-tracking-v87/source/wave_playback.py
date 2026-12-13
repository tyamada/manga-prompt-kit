"""Write the wave comparison board using the v86 camera."""
import subprocess

from PIL import Image, ImageDraw

from verify_v86 import SIZE, INK, BACKGROUND, FULL, FPS, HOLD, box_crop, font


def playback(path, a, b, title, detail, versions):
    args = ["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24",
            "-s",f"{SIZE[0]}x{SIZE[1]}","-r",str(FPS),"-i","-",
            "-c:v","libx264","-crf","18","-pix_fmt","yuv420p","-movflags","+faststart",str(path)]
    page = Image.new("RGB", SIZE, BACKGROUND)
    pen = ImageDraw.Draw(page)
    heading, label, small = (font(size) for size in (30,20,15))
    pen.text((20,12),f"瀬尾凪　{title}",fill=INK,font=heading)
    detail_box, detail_height, detail_label = detail
    for x, version in zip((16,784),versions,strict=True):
        pen.text((x+6,58),version,font=label,fill=INK)
        pen.text((x+332,139),detail_label,font=label,fill=INK)
    pen.line((768,55,768,837),fill="#bcc9d4")
    pen.text((20,860),"瀬尾凪 / こまいろ日和 / CC BY 4.0",fill=INK,font=small)
    with subprocess.Popen(args, stdin=subprocess.PIPE) as video:
        for i, images in enumerate(zip(a,b,strict=True)):
            for x, frame in zip((16,784),images,strict=True):
                picture = Image.fromarray(frame)
                page.paste(box_crop(picture,FULL,745),(x,88))
                page.paste(box_crop(picture,detail_box,detail_height),(x+332,174))
            pen.rectangle((1190,850,1522,882),fill=BACKGROUND)
            phase = ("開始前" if i < HOLD else "終了後" if i >= len(a)-HOLD
                     else f"{(i-HOLD)/FPS:.2f} 秒")
            pen.text((1516,862),phase,anchor="ra",font=small,fill=INK)
            video.stdin.write(page.tobytes())
        video.stdin.close()
        if video.wait():
            raise RuntimeError(f"Failed to write {path.name}")
