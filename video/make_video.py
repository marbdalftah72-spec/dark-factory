"""Assemble the demo video from the deck slides and real room screenshots."""
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_frames import caption  # noqa: E402

FRAMES = "video/frames"
OUT = "video/Dark-Factory.mp4"

# (frame, seconds)
timeline = [
    ("slide-1.png", 7),
    ("slide-2.png", 13),
    ("slide-3.png", 12),
    ("room-plan.png", 13),
    ("slide-5.png", 15),
    ("room-defect.png", 14),
    ("slide-4.png", 15),
    ("slide-6.png", 13),
    ("slide-7.png", 13),
    ("end.png", 6),
]


def build():
    missing = [f for f, _ in timeline if not os.path.exists(os.path.join(FRAMES, f))]
    if missing:
        print("missing frames:", missing)
    lines = []
    for frame, secs in timeline:
        path = os.path.join(FRAMES, frame)
        if os.path.exists(path):
            lines.append(f"file '{os.path.abspath(path)}'")
            lines.append(f"duration {secs}")
    lines.append(f"file '{os.path.abspath(os.path.join(FRAMES, timeline[-1][0]))}'")
    with open("video/concat.txt", "w") as fh:
        fh.write("\n".join(lines) + "\n")
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "video/concat.txt",
         "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "medium",
         "-crf", "20", "-movflags", "+faststart", OUT],
        check=True,
    )
    print("wrote", OUT)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "frames":
        caption("/downloads/cloud-browser-20261221-192529.png",
                "Live: BAND room, run r-0009 - the plan arrives", f"{FRAMES}/room-plan.png",
                "architect -> coder handoff, parsed by the header")
        caption("/downloads/cloud-browser-20261221-193535.png",
                "Live: the reviewer rejects a green build", f"{FRAMES}/room-defect.png",
                "DEFECT 1: header validation is too strict - DECISION: CHANGES")
        for src, dst, title, sub in [
            ("slide-7.png", "end.png", "Dark Factory", "github.com/marbdalftah72-spec/dark-factory"),
        ]:
            caption(os.path.join(FRAMES, src), title, os.path.join(FRAMES, dst), sub)
        print("frames done")
    else:
        build()
