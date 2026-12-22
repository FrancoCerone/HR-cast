"""Generate the HRcast student tutorial video (Italian slides + MP4)."""

from __future__ import annotations

import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "docs" / "tutorial"
VIDEO_PATH = ROOT / "docs" / "come-funziona.mp4"
LOGO_PATH = ROOT / "docs" / "logo.png"

W, H = 1920, 1080
BG = (14, 14, 16)
SURFACE = (26, 26, 30)
TEXT = (242, 242, 244)
MUTED = (161, 161, 170)
ACCENT = (245, 208, 0)
INK = (14, 14, 16)
LINE = (48, 48, 54)
GREEN = (74, 222, 128)

FONT_REG = "C:/Windows/Fonts/segoeui.ttf"
FONT_BOLD = "C:/Windows/Fonts/segoeuib.ttf"
FONT_TITLE = "C:/Windows/Fonts/impact.ttf"


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def wrap(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines or [""]


def new_canvas() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    draw.rectangle((0, 0, W, 8), fill=ACCENT)
    return img, draw


def paste_logo(img: Image.Image, xy: tuple[int, int], size: int = 64) -> None:
    logo = Image.open(LOGO_PATH).convert("RGBA").resize((size, size), Image.Resampling.LANCZOS)
    img.paste(logo, xy, logo)


def header(img: Image.Image, draw: ImageDraw.ImageDraw, kicker: str, step: str | None = None) -> None:
    paste_logo(img, (72, 36), 56)
    draw.text((144, 46), "HRCAST", font=font(FONT_TITLE, 42), fill=TEXT)
    draw.text((292, 54), "COME FUNZIONA", font=font(FONT_BOLD, 22), fill=ACCENT)
    if step:
        tw = draw.textlength(step, font=font(FONT_BOLD, 22))
        draw.text((W - 72 - tw, 54), step, font=font(FONT_BOLD, 22), fill=MUTED)
    draw.text((72, 128), kicker.upper(), font=font(FONT_BOLD, 22), fill=ACCENT)


def title(draw: ImageDraw.ImageDraw, text: str, y: int = 168) -> int:
    fnt = font(FONT_TITLE, 78)
    for line in wrap(draw, text, fnt, W - 144):
        draw.text((72, y), line, font=fnt, fill=TEXT)
        y += 82
    return y + 12


def bullets(draw: ImageDraw.ImageDraw, items: list[str], y: int, width: int = W - 180) -> int:
    body = font(FONT_REG, 34)
    bold = font(FONT_BOLD, 34)
    for item in items:
        draw.ellipse((78, y + 14, 96, y + 32), fill=ACCENT)
        lines = wrap(draw, item, body, width)
        for i, line in enumerate(lines):
            draw.text((118, y), line, font=bold if i == 0 and item.endswith(":") else body, fill=TEXT)
            y += 46
        y += 16
    return y


def card(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], heading: str, lines: list[str]) -> None:
    x1, y1, x2, y2 = box
    draw.rounded_rectangle(box, radius=24, fill=SURFACE, outline=LINE, width=2)
    draw.text((x1 + 28, y1 + 24), heading, font=font(FONT_BOLD, 28), fill=ACCENT)
    y = y1 + 78
    body = font(FONT_REG, 28)
    for line in lines:
        for wrapped in wrap(draw, line, body, x2 - x1 - 56):
            draw.text((x1 + 28, y), wrapped, font=body, fill=TEXT)
            y += 38
        y += 8


SLIDES: list[dict] = [
    {
        "kind": "title",
        "kicker": "Guida per gli allievi",
        "title": "Dal battito alla sala.",
        "subtitle": "Scarica HypeRate, collega fascia o orologio, copia l’ID e apri il link della lezione.",
        "seconds": 5,
    },
    {
        "kind": "bullets",
        "step": "01  /  12",
        "kicker": "Prima di iniziare",
        "title": "Cosa ti serve",
        "items": [
            "Un telefono con internet: iPhone oppure Android.",
            "Una fascia cardio Bluetooth, oppure uno smartwatch compatibile.",
            "Il link o il QR della sala, che ti dà il coach.",
            "HypeRate, l’app gratuita che legge il battito e crea il tuo ID.",
        ],
        "seconds": 7,
    },
    {
        "kind": "split",
        "step": "02  /  12",
        "kicker": "Scegli il tuo caso",
        "title": "Due strade diverse",
        "left_title": "Apple Watch",
        "left": [
            "Installa HypeRate su iPhone e Watch.",
            "Il monitoraggio parte dall’orologio, con Start.",
            "L’ID compare sul Watch.",
        ],
        "right_title": "Fascia cardio",
        "right": [
            "Installa HypeRate solo sul telefono.",
            "Collega la fascia dentro l’app.",
            "Il monitoraggio parte dal telefono, con Start.",
        ],
        "seconds": 8,
    },
    {
        "kind": "bullets",
        "step": "03  /  12",
        "kicker": "Installazione",
        "title": "Scarica HypeRate",
        "items": [
            "iPhone: App Store, cerca HypeRate. Serve iOS 16 o successivo.",
            "Se usi Apple Watch, installa HypeRate anche sull’orologio.",
            "Android: Google Play, cerca HypeRate.",
            "Wear OS: installa HypeRate anche sull’orologio.",
            "Pagina ufficiale: hyperate.io/downloads",
        ],
        "seconds": 8,
    },
    {
        "kind": "bullets",
        "step": "04  /  12",
        "kicker": "Permessi Apple Watch",
        "title": "Autorizza Salute e Bluetooth",
        "items": [
            "Accendi Bluetooth su iPhone e Watch, e tienili vicini.",
            "Quando HypeRate lo chiede, consenti l’accesso a Salute.",
            "Su iPhone: Impostazioni, Salute, Accesso dati e dispositivi, HypeRate.",
            "Attiva tutto, soprattutto Frequenza cardiaca.",
            "Senza questi permessi il Watch non invia il battito.",
        ],
        "seconds": 8,
    },
    {
        "kind": "bullets",
        "step": "05  /  12",
        "kicker": "Permessi fascia cardio",
        "title": "Bluetooth sì, pairing no",
        "items": [
            "Accendi il Bluetooth del telefono.",
            "Su Android accendi anche la Posizione: serve a trovare la fascia.",
            "Consenti a HypeRate Bluetooth e dispositivi nelle vicinanze.",
            "Non accoppiare la fascia dalle impostazioni Bluetooth del telefono.",
            "Collegala solo dentro HypeRate, altrimenti l’app non la vede.",
        ],
        "seconds": 8,
    },
    {
        "kind": "bullets",
        "step": "06  /  12",
        "kicker": "Preparazione",
        "title": "Indossa il dispositivo",
        "items": [
            "Fascia: inumidisci gli elettrodi e stringila sotto il petto.",
            "La fascia deve aderire, altrimenti resta spenta o perde il segnale.",
            "Apple Watch: cinturino aderente, sensore a contatto con la pelle.",
            "Chiudi le altre app cardio: Polar, Garmin, Wahoo. Occupano il Bluetooth.",
        ],
        "seconds": 7,
    },
    {
        "kind": "bullets",
        "step": "07  /  12",
        "kicker": "Controllo connessione",
        "title": "Verifica che si vedano",
        "items": [
            "Fascia: apri HypeRate sul telefono, cerca il dispositivo, selezionalo.",
            "Deve comparire il nome della fascia e un battito che si muove.",
            "Apple Watch: non cercarlo nell’app iPhone come se fosse una fascia.",
            "Apri HypeRate sul Watch e controlla che legga il battito.",
            "Se non compare, riavvicina telefono e fascia e riprova la ricerca.",
        ],
        "seconds": 8,
    },
    {
        "kind": "split",
        "step": "08  /  12",
        "kicker": "Avvio monitoraggio",
        "title": "Premi Start nel posto giusto",
        "left_title": "Apple Watch",
        "left": [
            "Apri HypeRate sull’orologio.",
            "Tocca Start.",
            "Aspetta che compaiano BPM e ID.",
        ],
        "right_title": "Fascia o fascia da braccio",
        "right": [
            "Apri HypeRate sul telefono.",
            "Tocca Start Session.",
            "Aspetta BPM e ID sotto il battito.",
        ],
        "seconds": 8,
    },
    {
        "kind": "bullets",
        "step": "09  /  12",
        "kicker": "Il codice da copiare",
        "title": "Prendi solo l’ID",
        "items": [
            "HypeRate mostra un codice corto, per esempio xQc7L.",
            "A HRcast serve solo quell’ID, non tutto il link.",
            "Lascialo attivo: se chiudi la sessione, il battito si ferma.",
            "Tieni HypeRate aperto o comunque non forzarne la chiusura.",
        ],
        "seconds": 7,
    },
    {
        "kind": "bullets",
        "step": "10  /  12",
        "kicker": "Ingresso in sala",
        "title": "Apri il link del coach",
        "items": [
            "Scansiona il QR, oppure apri il link della lezione.",
            "Se compare l’avviso ngrok, tocca Visit Site.",
            "Scrivi nome o codice, e incolla il HypeRate ID.",
            "Completa età, peso e frequenza a riposo, se richiesti.",
            "Segna il consenso e tocca Entra in live.",
        ],
        "seconds": 8,
    },
    {
        "kind": "bullets",
        "step": "11  /  12",
        "kicker": "Durante la lezione",
        "title": "Controlla che il battito arrivi",
        "items": [
            "Sul telefono devono comparire i BPM e il pallino del flusso HR.",
            "Scegli se pubblicare i tuoi dati nel gruppo, oppure tenerli solo per te.",
            "Non bloccare il telefono e non cambiare app a lungo.",
            "Tieni telefono e fascia vicini. Il Watch deve restare acceso.",
            "A fine lezione puoi fermare la sessione su HypeRate.",
        ],
        "seconds": 8,
    },
    {
        "kind": "bullets",
        "step": "12  /  12",
        "kicker": "Se qualcosa non va",
        "title": "Controlli rapidi",
        "items": [
            "Niente BPM: HypeRate è in Start e mostra un battito vero?",
            "ID sbagliato: copia di nuovo il codice, senza spazi.",
            "Fascia invisibile: togli il pairing dalle impostazioni e cerca di nuovo in HypeRate.",
            "Watch a zero: riapri i permessi Salute e riavvia Start sull’orologio.",
            "Pagina ferma: ricarica il link della sala e rientra in live.",
        ],
        "seconds": 8,
    },
    {
        "kind": "title",
        "kicker": "Sei pronto",
        "title": "Start, ID, link.",
        "subtitle": "HypeRate legge il battito. HRcast lo porta in sala. I dati del gruppo li pubblichi solo se lo scegli tu.",
        "seconds": 6,
    },
]


def render_slide(slide: dict) -> Image.Image:
    img, draw = new_canvas()
    kind = slide["kind"]

    if kind == "title":
        paste_logo(img, (72, 80), 92)
        draw.text((184, 102), "HRCAST", font=font(FONT_TITLE, 54), fill=TEXT)
        draw.text((72, 250), slide["kicker"].upper(), font=font(FONT_BOLD, 26), fill=ACCENT)
        y = 300
        for line in wrap(draw, slide["title"], font(FONT_TITLE, 110), W - 160):
            draw.text((72, y), line, font=font(FONT_TITLE, 110), fill=TEXT)
            y += 118
        y += 20
        for line in wrap(draw, slide["subtitle"], font(FONT_REG, 36), 1400):
            draw.text((72, y), line, font=font(FONT_REG, 36), fill=MUTED)
            y += 50
        draw.rounded_rectangle((72, 900, 620, 980), radius=40, fill=ACCENT)
        draw.text((108, 918), "GUIDA ALLIEVI  ·  2026", font=font(FONT_BOLD, 28), fill=INK)
        return img

    header(img, draw, slide["kicker"], slide.get("step"))
    y = title(draw, slide["title"])

    if kind == "bullets":
        bullets(draw, slide["items"], y + 10)
        return img

    card(draw, (72, y + 8, 930, 980), slide["left_title"], slide["left"])
    card(draw, (990, y + 8, 1848, 980), slide["right_title"], slide["right"])
    return img


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    frames: list[tuple[Path, int]] = []
    for i, slide in enumerate(SLIDES, start=1):
        path = OUT_DIR / f"slide-{i:02d}.png"
        render_slide(slide).save(path, "PNG")
        frames.append((path, int(slide["seconds"])))

    concat = OUT_DIR / "concat.txt"
    lines = []
    for path, seconds in frames:
        lines.append(f"file '{path.as_posix()}'")
        lines.append(f"duration {seconds}")
    lines.append(f"file '{frames[-1][0].as_posix()}'")
    concat.write_text("\n".join(lines) + "\n", encoding="utf-8")

    cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(concat),
        "-vf",
        "fps=30,format=yuv420p",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(VIDEO_PATH),
    ]
    subprocess.run(cmd, check=True)
    print(f"Wrote {VIDEO_PATH}")


if __name__ == "__main__":
    main()
