from PIL import Image, ImageDraw, ImageFont
import math, os, subprocess
import numpy as np

W, H = 720, 1280
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "videos", "generated"))
os.makedirs(OUT, exist_ok=True)
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

SCENES = [
    ("IN THIS TOWN…", "NOBODY HAS A SHADOW."),
    ("THEY ALL SAID THE SAME THING", "“DON’T LOOK AT THE CLOCK TOWER.”"),
    ("BUT AT 11:59…", "MY SHADOW MOVED FIRST."),
    ("I RAN TO THE TOWER", "THE DOOR WAS ALREADY OPEN."),
    ("THEN I SAW THE TRUTH", "A ROOM FULL OF SHADOWS."),
    ("ONE OF THEM WHISPERED…", "“YOU’RE NOT THE NEW KID.”"),
    ("I LOOKED DOWN…", "I HAD NO SHADOW EITHER."),
]
NARRATION = (
    "In this town, nobody had a shadow. Not even at noon. Every neighbor smiled, "
    "then warned me to stay away from the old clock tower. Last night, my shadow "
    "waved at me. I was standing completely still. I ran to the tower. The door "
    "creaked open, and my name was carved inside. Behind the clock was a room full "
    "of trapped shadows, all trying to escape. One shadow whispered: You're not "
    "the new kid. You're the one who left us. I looked down. I had no shadow. "
    "Then the clock struck twelve… and everyone disappeared."
)

def main():
    wav = os.path.join(OUT, "voice.wav")
    subprocess.run(["espeak", "-s", "158", "-p", "38", "-a", "170", "-w", wav, NARRATION], check=True)
    duration = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", wav
    ]).decode().strip())
    weights = [len(s[0].split()) + len(s[1].split()) for s in SCENES]
    lengths = [duration * w / sum(weights) for w in weights]
    starts, elapsed = [], 0.0
    for length in lengths:
        starts.append(elapsed)
        elapsed += length
    frames = os.path.join(OUT, "frames")
    os.makedirs(frames, exist_ok=True)
    fps = 8
    xs, ys = np.arange(W)[None, :], np.arange(H)[:, None]
    f1, f2 = ImageFont.truetype(FONT_B, 43), ImageFont.truetype(FONT_B, 32)

    for index in range(math.ceil(duration * fps)):
        sec = index / fps
        scene = max(i for i, start in enumerate(starts) if start <= sec)
        local = (sec - starts[scene]) / lengths[scene]
        glow = np.maximum(0, 1 - np.sqrt(((xs - 360) / 600) ** 2 + ((ys - 450) / 850) ** 2))
        pulse = (np.sin(sec * 1.4 + xs * .008 + ys * .004) + 1) * 2
        pixels = np.stack([7 + glow * 15 + pulse, 10 + glow * 18 + pulse,
                           25 + glow * 35 + pulse * 2], axis=2).clip(0, 255).astype("uint8")
        image = Image.fromarray(pixels, "RGB")
        draw = ImageDraw.Draw(image, "RGBA")
        for j in range(9):
            bx, bh = j * 95 - 20, 180 + (j * 47 % 160)
            draw.rectangle((bx, 850 - bh, bx + 72, 850), fill=(20, 27, 49, 255),
                           outline=(62, 75, 112, 180), width=3)
            for wy in range(850 - bh + 25, 830, 45):
                for wx in range(bx + 12, bx + 62, 25):
                    draw.rectangle((wx, wy, wx + 10, wy + 17), fill=(120, 150, 200, 80))
        draw.rectangle((286, 470, 434, 880), fill=(31, 39, 64, 255), outline=(130, 145, 190, 255), width=5)
        draw.polygon([(270, 470), (360, 350), (450, 470)], fill=(39, 48, 77, 255), outline=(140, 150, 190, 255))
        draw.ellipse((315, 525, 405, 615), fill=(7, 10, 24, 255), outline=(205, 215, 240, 255), width=5)
        draw.line((360, 570, 360 + 28 * math.cos(sec * 1.7), 570 + 28 * math.sin(sec * 1.7)),
                  fill=(245, 75, 90, 255), width=5)
        ax = 360 + int(math.sin(sec * .7) * 22)
        draw.rectangle((ax - 48, 770, ax + 48, 930), fill=(72, 116, 190, 255), outline=(175, 205, 255, 255), width=4)
        draw.rectangle((ax - 42, 690, ax + 42, 770), fill=(220, 170, 125, 255), outline=(255, 220, 180, 255), width=4)
        draw.rectangle((ax - 55, 930, ax - 8, 1050), fill=(35, 45, 75, 255))
        draw.rectangle((ax + 8, 930, ax + 55, 1050), fill=(35, 45, 75, 255))
        top, subtitle = SCENES[scene]
        y = 120 - int(18 * math.sin(min(1, local) * math.pi / 2))
        for text, top_y, font in [(top, y, f1), (subtitle, y + 76, f2)]:
            bounds = draw.textbbox((0, 0), text, font=font)
            width = bounds[2] - bounds[0]
            draw.rounded_rectangle(((W-width)//2-22, top_y-12, (W+width)//2+22, top_y+bounds[3]+20),
                                   radius=18, fill=(5, 8, 20, 210), outline=(125, 145, 210, 180), width=2)
            draw.text(((W-width)//2, top_y), text, font=font, fill=(255, 255, 255, 255),
                      stroke_width=1, stroke_fill=(10, 15, 35, 255))
        draw.rounded_rectangle((50, 1160, 670, 1174), radius=7, fill=(50, 58, 83, 230))
        draw.rounded_rectangle((50, 1160, 50 + 620 * sec / duration, 1174), radius=7, fill=(130, 190, 255, 255))
        draw.text((50, 1200), "ROBLOX STORY  •  PART 1", font=ImageFont.truetype(FONT_B, 20),
                  fill=(180, 195, 225, 255))
        image.save(os.path.join(frames, f"{index:05d}.jpg"), quality=86)

    video = os.path.join(OUT, "in-this-town-nobody-has-a-shadow.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps),
                    "-i", os.path.join(frames, "%05d.jpg"), "-i", wav,
                    "-c:v", "libx264", "-preset", "ultrafast", "-crf", "32",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
                    "-shortest", "-movflags", "+faststart", video], check=True)
    print(f"Created {video}")

if __name__ == "__main__":
    main()
