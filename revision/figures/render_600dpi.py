"""Render Figure 4 (revised) and Figure 12 at 600 dpi from their vector PDFs.
Requires pdftoppm (poppler) and Pillow. Run from revision/figures/.
The renders are pixel-identical in content to the figures in the article; only the resolution differs."""
import subprocess, tempfile, os
from PIL import Image
jobs = [('Figure4_rev1.pdf', 'Figure4_rev1_600dpi.png'),
        ('../../figures/out/fig12.pdf', 'Figure12_600dpi.png')]
with tempfile.TemporaryDirectory() as d:
    for src, out in jobs:
        stem = os.path.join(d, 'r')
        subprocess.run(['pdftoppm', '-r', '600', '-png', '-singlefile', src, stem], check=True)
        Image.open(stem + '.png').convert('RGB').save(out, dpi=(600, 600))
        print(out, Image.open(out).size)
