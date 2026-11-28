"""Check artistic invariants and optionally validate the encoded release movie."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from film import CUE_MS, DURATION, FPS, H, MUSIC_START_MS, ROWS, COLS, SCENES, W
from film import glyph, render_frame, source_lines, stage


def verify_score():
    cues = json.loads(Path(__file__).with_name('data').joinpath('cues.json').read_text('utf-8'))
    assert len(SCENES) == len(CUE_MS) == len(source_lines()) == 6
    assert all(b > a for a, b in zip(CUE_MS, CUE_MS[1:]))
    assert cues['reel']['song_out_ms'] - MUSIC_START_MS == DURATION * 1000
    assert tuple(c['song_ms'] - MUSIC_START_MS for c in cues['primary']['cues'][:6]) == (
        0, 8220, 16022, 23824, 30697, 38684,
    )
    marks = set()
    for i in range(DURATION * FPS):
        grid = stage(i / FPS)
        assert all(0 <= x < COLS and 0 <= y < ROWS for x, y in grid.cells)
        marks.update(char for char, _ in grid.cells.values())
    for char in marks:
        assert char.isascii() and char.isprintable() and glyph(char).getbbox(), repr(char)
    instants = [0, 5, 16.033, 30.7, 38.7, 43.9, 44.9667]
    hashes = {t: hashlib.sha256(render_frame(t).tobytes()).hexdigest() for t in instants}
    for t in reversed(instants):
        assert hashlib.sha256(render_frame(t).tobytes()).hexdigest() == hashes[t]
    assert len(set(hashes.values())) == len(instants)
    print(f'{DURATION*FPS} frames, {len(marks)} visible ASCII marks, six music anchors, seven seek checks.')


def verify_video(path):
    command = ['ffprobe', '-v', 'error', '-count_frames', '-show_streams', '-show_format',
               '-of', 'json', str(path)]
    meta = json.loads(subprocess.check_output(command))
    stream, = meta['streams']
    assert stream['codec_name'] == 'h264' and stream['codec_type'] == 'video'
    assert (stream['width'], stream['height']) == (W, H)
    assert stream['pix_fmt'] == 'yuv420p' and stream['avg_frame_rate'] == f'{FPS}/1'
    assert int(stream['nb_read_frames']) == DURATION * FPS
    assert abs(float(meta['format']['duration']) - DURATION) < 0.0001
    print('Decoded frames, exact duration, single video stream and pixel format verified.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--video', type=Path)
    options = parser.parse_args()
    verify_score()
    if options.video:
        verify_video(options.video)
