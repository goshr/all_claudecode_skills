"""Render all frames in parallel and pipe them in order to ffmpeg (silent video)."""
import subprocess, sys, os
from multiprocessing import Pool
import shots
from engine import W, H, FPS

OUT = os.path.join(os.path.dirname(__file__), 'out'); os.makedirs(OUT, exist_ok=True)
N = int(round(shots.DUR * FPS))


def job(i):
    return shots.render_frame(i / FPS).tobytes()


if __name__ == '__main__':
    path = os.path.join(OUT, os.environ.get('SILENT', 'video_silent.mp4'))
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for k, b in enumerate(p.imap(job, range(N), chunksize=4)):
            ff.stdin.write(b)
            if k % 150 == 0: print(k, '/', N, flush=True)
    ff.stdin.close(); ff.wait(); print('done', path)
