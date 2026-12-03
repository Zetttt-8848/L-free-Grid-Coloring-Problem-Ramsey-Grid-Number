"""Use compact, portable ASCII to publish the independently replayed support lists."""
import base64
import json
import lzma
from pathlib import Path


root = Path(__file__).resolve().parent
original = (root / "packings24.json").read_bytes()
assert len(json.loads(original)) == 441
result = base64.b64encode(lzma.compress(original, preset=9))
(root / "supports.xz.b64").write_bytes(result + b"\n")
