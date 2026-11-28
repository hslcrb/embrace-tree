"""Reproducible reel, poster, contact sheet or a printable terminal frame."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from PIL import Image
from film import DURATION, FPS, H, W, render_frame, stage


def video(path):
    ffmpeg = shutil.which('ffmpeg')
    if not ffmpeg:
        raise SystemExit('Install FFmpeg with libx264 and add ffmpeg to PATH.')
    # Keep a previous successful export intact if the encoder fails or is interrupted.
    with tempfile.TemporaryDirectory(dir=path.parent) as work:
        target = Path(work)/'render.mp4'
        command = [ffmpeg,'-hide_banner','-loglevel','error','-f','rawvideo',
                   '-pixel_format','rgb24','-video_size',f'{W}x{H}','-framerate',str(FPS),
                   '-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','17',
                   '-threads','4','-vf','scale=out_color_matrix=bt709:out_range=tv',
                   '-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709',
                   '-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',
                   '-metadata','title=품 / Embrace Tree','-metadata','artist=문예화',
                   '-y',str(target)]
        with subprocess.Popen(command,stdin=subprocess.PIPE) as proc:
            try:
                for i in range(FPS*DURATION):
                    proc.stdin.write(render_frame(i/FPS).tobytes())
                    if i % (FPS*5)==0:
                        print(f'{i//FPS:02d} / {DURATION}s',flush=True)
                proc.stdin.close()
                if proc.wait():
                    raise RuntimeError('FFmpeg could not finish the reel.')
            except BaseException:
                proc.kill()
                proc.wait()
                raise
        os.replace(target,path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest='mode',required=True)
    for name, suffix in [('video','mp4'),('still','png'),('sheet','jpg'),('ascii','txt')]:
        sub = modes.add_parser(name)
        sub.add_argument('output',type=Path,help=f'Destination .{suffix} file')
        if name in ('still','ascii'):
            sub.add_argument('--at',type=float,default=42.4,help='Reel seconds [0,45].')
    args = parser.parse_args()
    if hasattr(args,'at') and not 0 <= args.at <= DURATION:
        parser.error('--at must be between 0 and 45 seconds.')
    args.output.parent.mkdir(parents=True,exist_ok=True)
    if args.mode=='video':
        video(args.output)
    elif args.mode=='ascii':
        args.output.write_bytes(stage(args.at).plain().encode('ascii'))
    elif args.mode=='still':
        render_frame(args.at).save(args.output)
    else:
        width = 320
        height = round(H*width/W)
        margin = 8
        sheet = Image.new('RGB',(3*width+4*margin,2*height+3*margin),'#0D171D')
        for i,t in enumerate((3.2,12,20,27,35,42.5)):
            frame = render_frame(t).resize((width,height),Image.Resampling.LANCZOS)
            sheet.paste(frame,(margin+(i%3)*(width+margin),margin+(i//3)*(height+margin)))
        sheet.save(args.output,quality=92,subsampling=0)


if __name__=='__main__':
    main()
