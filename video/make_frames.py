"""Turn the deck pages and live room screenshots into 1280x720 video frames."""
import os
import subprocess

from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 720
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def pdf_page(pdf, page):
    base = f"video/frames/pdf-{page}"
    subprocess.run(
        ["pdftoppm", "-f", str(page), "-l", str(page), "-r", "120", "-png",
         "-scale-to-x", str(W), "-scale-to-y", str(H), pdf, base],
        check=True,
    )
    for name in sorted(os.listdir("video/frames")):
        if name.startswith(f"pdf-{page}") and name.endswith(".png"):
            return os.path.join("video/frames", name)
    raise RuntimeError(f"no render for page {page}")


def caption(img_path, text, out_path, sub=None):
    im = Image.open(img_path).convert("RGB").resize((W, H))
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([0, H - 118, W, H], fill=(8, 10, 14, 235))
    d.rectangle([0, H - 118, W, H - 115], fill=(138, 180, 248, 255))
    d.text((44, H - 92), text, font=ImageFont.truetype(BOLD, 34), fill=(232, 234, 237))
    if sub:
        d.text((44, H - 46), sub, font=ImageFont.truetype(REG, 21), fill=(154, 160, 166))
    im.save(out_path)
    return out_path


SLIDES = {
    1: ("Dark Factory - a lights-out software factory", "Starfield Labs x BAND hackathon - open-weight models only"),
    2: ("The line: five seats, one BAND room", "architect - coder - reviewer - verifier, each its own process and identity"),
    3: ("The protocol: a mention is the handoff", "run.json gate, sandboxed tools, real pytest, bounded rounds"),
    4: ("What the run cost", "numbers read from runs/<id>/metrics.jsonl, not projected"),
    5: ("The bad result the reviewer caught", "verbatim from the BAND room"),
    6: ("Defects the factory caught in itself", "four, each with the fix"),
    7: ("Stage reached", "what works, what is still open"),
}

if __name__ == "__main__":
    os.makedirs("video/frames", exist_ok=True)
    for page, (text, sub) in SLIDES.items():
        render = pdf_page("deck/Dark-Factory-Deck.pdf", page)
        caption(render, text, f"video/frames/slide-{page}.png", sub)
    print("slides done")
