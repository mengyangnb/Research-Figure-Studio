"""Maintainer action only. Requires pscript 0.8.1, see PSCRIPT-LICENSE.txt."""
from hashlib import sha256
from pathlib import Path
from pscript import py2js
p=Path(__file__).with_name("drawing.py")
text=p.read_text(encoding="utf-8")
p.with_suffix(".js").write_text("// "+sha256(text.encode()).hexdigest()+"\n"+str(py2js(text))+"\n",encoding="utf-8")
