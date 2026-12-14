"""Assemble the Short: rendered frames -> 1080x1920, dip to black on the 'hold that thought' turn,
zach-d-films style captions (1-3 words, timed to the voice), voice levelled to -14 LUFS.
    python3 finish.py [out.mp4]"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.join(HERE, '../../repos/claude-animation-skills/skills/zach-d-films/engine')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'cone_snail_short.mp4')
DIP = (20.5, 20.88, 21.15)  # fade out start, cut, fade in end


def captions():
    js = subprocess.run(['python3', os.path.join(ENGINE, 'captions.py'), os.path.join(HERE, 'audio/vo.words.json')],
                        capture_output=True, text=True, check=True).stdout
    caps = [(float(a), json.loads('"%s"' % b.replace("\\'", "'"))) for a, b in re.findall(r"\[([\d.]+), '((?:[^'\\]|\\.)*)'", js)]
    end = float(re.search(r"run\?', ([\d.]+)\]", js).group(1)) if "run?'" in js else caps[-1][0] + 0.8
    assert len(caps) > 20, 'captions.py output changed'
    return [(t, txt, caps[i + 1][0] if i + 1 < len(caps) else end) for i, (t, txt) in enumerate(caps)]


def ts(t):
    return '%d:%02d:%05.2f' % (t // 3600, t % 3600 // 60, t % 60)


def write_ass(path):
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Montserrat ExtraBold,76,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,5,3,2,80,80,400,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for t0, txt, t1 in captions():
        # pop-in: start slightly larger, settle in 120 ms
        lines.append('Dialogue: 0,%s,%s,Cap,,0,0,0,,{\\fscx112\\fscy112\\t(0,120,\\fscx100\\fscy100)}%s' % (ts(t0), ts(t1), txt))
    open(path, 'w').write(head + '\n'.join(lines) + '\n')


def main():
    ass = os.path.join(HERE, 'captions.ass')
    write_ass(ass)
    frames = sorted(f for f in os.listdir(os.path.join(HERE, 'frames')) if f.endswith('.png'))
    n = len(frames)
    assert n >= 1480, 'only %d frames rendered' % n
    a, cut, b = DIP
    grade = 'scale=1080:1920:flags=lanczos,unsharp=5:5:0.6,eq=saturation=1.08:contrast=1.03'
    fc = (f"[0:v]{grade},split[p][q];"
          f"[p]trim=end={cut},setpts=PTS-STARTPTS,fade=t=out:st={a}:d={cut - a}[v1];"
          f"[q]trim=start={cut},setpts=PTS-STARTPTS,fade=t=in:st=0:d={b - cut}[v2];"
          f"[v1][v2]concat=n=2:v=1:a=0,subtitles={ass}:fontsdir={os.path.join(HERE, 'fonts')}[v];"
          f"[1:a]apad,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    cmd = ['ffmpeg', '-y', '-v', 'error', '-framerate', '30', '-i', os.path.join(HERE, 'frames/f_%04d.png'),
           '-i', os.path.join(HERE, 'audio/vo.wav'), '-filter_complex', fc, '-map', '[v]', '-map', '[a]',
           '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', '30',
           '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', OUT]
    subprocess.run(cmd, check=True)
    print('wrote', OUT, n, 'frames')


if __name__ == '__main__':
    main()
