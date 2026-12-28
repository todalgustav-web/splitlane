#!/usr/bin/env python3
"""Give the offline cache a version made from the game files. Run before every push."""
import hashlib, pathlib, re
root = pathlib.Path(__file__).resolve().parent.parent
files = ['index.html', 'game.js', 'pwa.js', 'manifest.webmanifest'] + sorted(str(p.relative_to(root)) for p in (root / 'icons').glob('*.png'))
version = hashlib.sha256(b''.join((root / f).read_bytes() for f in files)).hexdigest()[:10]
sw = root / 'sw.js'
sw.write_text(re.sub(r"const VERSION='[^']*'", f"const VERSION='{version}'", sw.read_text()))
print('offline cache version', version)
