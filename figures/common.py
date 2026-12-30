"""Shared plotting style and export helpers for the five paper figures."""

from contextlib import contextmanager
from pathlib import Path
import csv
import hashlib
import json
import os
import tempfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs" / "figures"
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / "outputs" / "font-cache"))

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
import numpy as np


def read(source):
    with (ROOT / source).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


@contextmanager
def paper_style():
    """Keep the temporary subset fonts available until both formats are saved."""
    with tempfile.TemporaryDirectory() as tmp, mpl.rc_context():
        mpl.rcParams["font.family"] = serif(tmp)
        yield


def serif(tmp):
    """Use the template's Libertine. Convert a temporary subset to TrueType
    for correct Type 42 embedding by Matplotlib's PDF backend on macOS."""
    from fontTools import subset
    from fontTools.ttLib import TTFont, newTable
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.pens.cu2quPen import Cu2QuPen

    dirs = [
        Path.home() / "Library/Caches/TectonicProject.Tectonic/bundles/data",
        Path.home() / ".cache/Tectonic/bundles/data",
    ]
    if "LIBERTINE_DIR" in os.environ:
        dirs.insert(0, Path(os.environ["LIBERTINE_DIR"]))
    folder = next(
        (
            f.parent
            for d in dirs
            for f in d.glob("**/LinLibertine_R.otf")
            if (f.parent / "LinLibertine_RB.otf").exists()
        ),
        None,
    )
    if not folder:
        print("Linux Libertine unavailable. Using STIXGeneral. Set LIBERTINE_DIR to reproduce.")
        return "STIXGeneral"
    for subfamily in ("R", "RB"):
        font = TTFont(folder / ("LinLibertine_" + subfamily + ".otf"))
        options = subset.Options()
        options.drop_tables += ["FFTM", "GPOS", "GSUB", "GDEF"]
        keep = subset.Subsetter(options=options)
        keep.populate(unicodes=list(range(32, 127)) + list(map(ord, "−–ρτΔα×≤≥·′")))
        keep.subset(font)
        glyphs = font.getGlyphSet()
        quad = newTable("glyf")
        quad.glyphs = {}
        for name in font.getGlyphOrder():
            pen = TTGlyphPen(None)
            glyphs[name].draw(Cu2QuPen(pen, max_err=0.35, reverse_direction=True))
            quad.glyphs[name] = pen.glyph()
        font["glyf"] = quad
        font["loca"] = newTable("loca")
        del font["CFF "]
        font.sfntVersion = "\x00\x01\x00\x00"
        font["maxp"].tableVersion = 0x10000
        font["maxp"].maxZones = 1
        for tag in (
            "maxTwilightPoints",
            "maxStorage",
            "maxFunctionDefs",
            "maxInstructionDefs",
            "maxStackElements",
            "maxSizeOfInstructions",
        ):
            setattr(font["maxp"], tag, 0)
        font["post"].formatType = 3.0
        path = Path(tmp) / ("LinLibertine_" + subfamily + ".ttf")
        font.save(path)
        fm.fontManager.addfont(path)
    return fm.FontProperties(fname=str(Path(tmp) / "LinLibertine_R.ttf")).get_name()


INK = "#20272D"
DARK = "#455360"
GRAY = "#657583"
FAINT = "#D9E0E5"
BASE = ["#000000", "#0072B2", "#D55E00"]
BLUE, ORANGE = BASE[1:3]
NAVY = "#005E91"
RUST = "#A8430B"
TEAL = "#006D64"


def canvas(w, h):
    mpl.rcParams.update(
        {
            "font.size": 9,
            "axes.titlesize": 9.5,
            "axes.labelsize": 9.5,
            "xtick.labelsize": 8.5,
            "ytick.labelsize": 8.5,
            "text.color": INK,
            "axes.labelcolor": INK,
            "axes.edgecolor": GRAY,
            "xtick.color": INK,
            "ytick.color": INK,
            "axes.linewidth": 0.55,
            "axes.unicode_minus": True,
            "xtick.top": False,
            "ytick.right": False,
            "xtick.minor.visible": False,
            "ytick.minor.visible": False,
            "xtick.major.size": 2.4,
            "ytick.major.size": 0,
            "xtick.major.width": 0.55,
            "xtick.direction": "out",
            "xtick.major.pad": 3.3,
            "ytick.major.pad": 4,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "legend.frameon": False,
            "legend.fontsize": 8.5,
            "lines.linewidth": 1.15,
            "pdf.fonttype": 42,
            "pdf.compression": 6,
            "svg.fonttype": "path",
            "savefig.bbox": None,
            "savefig.facecolor": "white",
            "figure.facecolor": "white",
        }
    )
    return plt.figure(figsize=(w / 72, h / 72), dpi=144)


def axes(f, x, y, w, h):
    fw, fh = f.get_size_inches() * 72
    return f.add_axes([x / fw, y / fh, w / fw, h / fh])


def surface(w, h):
    f = canvas(w, h)
    ax = axes(f, 0, 0, w, h)
    ax.set(xlim=(0, w), ylim=(0, h))
    ax.axis("off")
    return f, ax


def label(ax, x, y, s, sz=9, c=INK, weight="normal", align="center", **kw):
    return ax.text(x, y, s, fontsize=sz, va="center", ha=align, weight=weight, color=c, **kw)


def finish(fig, n, source, detail, out=OUT):
    """Save PDF and SVG, then record the plotted input for this figure."""
    out.mkdir(exist_ok=True, parents=True)
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    bounds = fig.bbox.padded(0.5)
    for t in fig.findobj(mpl.text.Text):
        if not t.get_visible() or not t.get_text():
            continue
        bbox = t.get_window_extent(renderer)
        if not all(bounds.contains(*corner) for corner in bbox.get_points()):
            print("Check text bounds", n, t.get_text(), bbox.bounds)
    for fmt in ["pdf", "svg"]:
        fig.savefig(
            out / f"fig{n}.{fmt}",
            transparent=False,
            metadata={"Creator": "Jidi analysis / Matplotlib"},
        )
    path = ROOT / source
    manifest = out / "manifest.json"
    book = json.loads(manifest.read_text(encoding="utf8")) if manifest.exists() else {}
    book[str(n)] = {
        "input": path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path.name,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "points": list(np.round(72 * fig.get_size_inches(), 1)),
        "summary": detail,
    }
    manifest.write_text(json.dumps(book, indent=2, sort_keys=True) + "\n", encoding="utf8")
    plt.close(fig)
    print(
        f"Figure {n} exported to {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out} as PDF and SVG."
    )
