from PIL import Image, ImageDraw, ImageFont
import os


def main():
    os.makedirs("assets", exist_ok=True)
    size = 256
    img = Image.new("RGBA", (size, size), (11, 19, 43, 255))
    d = ImageDraw.Draw(img)
    # Gradient ring
    for r in range(size // 2 - 4, size // 2 - 20, -1):
        d.ellipse([(size//2 - r, size//2 - r), (size//2 + r, size//2 + r)], outline=(240, 98, 146, 120), width=2)
    # Center text
    try:
        font = ImageFont.truetype("arial.ttf", 116)
    except Exception:
        font = ImageFont.load_default()
    text = "CM"
    try:
        bbox = d.textbbox((0, 0), text, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    except Exception:
        # Fallback estimate
        tw, th = 120, 120
    d.text(((size - tw)//2, (size - th)//2 - 8), text, fill=(255, 255, 255, 255), font=font)
    out = os.path.join("assets", "ciphermorph.ico")
    img.save(out, format="ICO", sizes=[(256,256), (128,128), (64,64), (32,32), (16,16)])
    print("Icon written to", out)


if __name__ == "__main__":
    main()
