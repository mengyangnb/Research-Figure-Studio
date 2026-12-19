"""Render the nine window positions in row-major order, using the same figures as draw.py."""
from pathlib import Path
from io import BytesIO
from tempfile import TemporaryDirectory
import argparse, subprocess, sys, json
from PIL import Image
import fitz

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, required=True, help="Path of a new GIF")
    dest = ap.parse_args().out
    dest.parent.mkdir(parents=True, exist_ok=True)
    frames = []
    with TemporaryDirectory() as work:
        for i in range(9):
            r, c = divmod(i, 3)
            case = Path(work) / str(i)
            subprocess.run([sys.executable, str(Path(__file__).with_name("draw.py")),
                            "--row", str(r+1), "--col", str(c+1), "--out", str(case)],
                           stdout=subprocess.DEVNULL, check=True)
            values = json.loads((case / "values.json").read_text(encoding="utf-8"))
            assert values["index"] == i+1
            assert values["vector"][i] == values["output"][r][c] == sum(values["row_sums"])
            with fitz.open(case / "Figure.pdf") as pdf:
                pixels = pdf[0].get_pixmap(matrix=fitz.Matrix(3, 3), alpha=False)
                frames.append(Image.open(BytesIO(pixels.tobytes("png"))).convert("RGB"))
    with dest.open("xb") as out:
        frames[0].save(out, format="GIF", save_all=True, append_images=frames[1:],
                       duration=[1380,1060,1060,1060,1880,1060,1060,1060,1380],
                       loop=0, disposal=2, optimize=True)
    with Image.open(dest) as movie:
        assert movie.n_frames == 9
    print(dest)

if __name__ == "__main__":
    main()
