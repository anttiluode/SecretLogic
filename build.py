import base64
from pathlib import Path
import json


def read(name):
    return json.loads(Path(name + ".json").read_text())


D = read("text")
D["transfer"] = read("transfer")
D["planes"] = read("planes")
D["pairs"] = [s.split() for s in Path("pairs.txt").read_text().splitlines() if s]
D["painted"] = Path("painted.txt").read_text().split()
D["scores"] = read("scores")
D["edges"] = read("edges")
D["pixels"] = read("pixels")
Path("data.js").write_text("const D=" + json.dumps(D, separators=(",", ":")) + ";\n")
# Optional standalone viewer with all measurements and original JPEGs embedded.


html = Path("index.html").read_text(encoding="utf-8")
media = {
    p: "data:image/jpeg;base64," + base64.b64encode(Path(p).read_bytes()).decode()
    for p in D["scores"]
}
html = html.replace(
    '<script src="data.js"></script>',
    "<script>window.media="
    + json.dumps(media)
    + ";"
    + Path("data.js").read_text()
    + "</script>",
)
html = html.replace(
    '<script src="atlas.js"></script>',
    "<script>" + Path("atlas.js").read_text(encoding="utf-8") + "</script>",
)
html = html.replace('href="README.md"', 'href="SecretLogic/README.md"')
html = html.replace('href="turn.html"', 'href="BorrowedTurn.html"')
html = html.replace('href="opposite.html"', 'href="OppositeLab.html"')
html = html.replace('href="signal.html"', 'href="TokenEQ.html"')
Path("../SecretLogic.html").write_text(html, encoding="utf-8")
