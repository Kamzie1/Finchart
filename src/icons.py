import io
import sys
from pathlib import Path
import cairosvg
from PIL import Image, ImageTk


def resource_path(relative_path: str) -> Path:
    """Works both during normal dev runs and inside a PyInstaller --onefile .exe."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    return base / relative_path


def load_svg_icon(filename: str, mode: str, size: int = 24) -> ImageTk.PhotoImage:
    svg_path = resource_path(f"assets/icons/{mode}/{filename}")
    svg_bytes = svg_path.read_bytes()

    png_bytes = cairosvg.svg2png(bytestring=svg_bytes, output_width=size, output_height=size)
    image = Image.open(io.BytesIO(png_bytes))
    return ImageTk.PhotoImage(image)