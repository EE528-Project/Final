"""Render slide equations with LaTeX (pdflatex + pdftocairo) to transparent PNG.

Output: eq_<name>.png in this folder, natural size = 10 pt text at 600 dpi.
"""
import os
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
NAVY = "1F3081"
EQS = {
    # tau: threshold, k: dial, N: samples per page, y: filter output, L: chosen baseline
    "tau": r"\tau \;=\; k\,\hat{\sigma},\qquad \hat{\sigma} \;=\; \sqrt{\pi/2}\;\cdot\;\frac{1}{N}\sum_{n=1}^{N}\bigl|\,y[n]-L_{c^*}[n]\,\bigr|"
           r"\qquad c^* \;=\; \arg\min_{c}\;\sum_{n=1}^{N}\bigl|\,y[n]-L_c[n]\,\bigr|",
    # h: matched-filter taps (16), h_zm: zero-mean taps
    "hzm": r"h_{\mathrm{zm}}[i] \;=\; h[i]-\frac{1}{16}\sum_{j=0}^{15}h[j]",
    # s: pulse shape, s-bar: its mean
    "eta": r"\eta \;=\; \frac{\lVert s-\bar{s}\rVert^{2}}{\lVert s\rVert^{2}}",
}
TEX = r"""\documentclass[border=2pt]{standalone}
\usepackage{amsmath,amssymb,xcolor}
\begin{document}\color[HTML]{%s}$\displaystyle %s$\end{document}
"""

for name, body in EQS.items():
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, "e.tex"), "w").write(TEX % (NAVY, body))
        subprocess.run(["pdflatex", "-interaction=nonstopmode", "e.tex"], cwd=d, check=True,
                       stdout=subprocess.DEVNULL)
        out = os.path.join(HERE, "eq_" + name)
        subprocess.run(["pdftocairo", "-png", "-transp", "-r", "600", "-singlefile",
                        os.path.join(d, "e.pdf"), out], check=True)
        print(out + ".png")
