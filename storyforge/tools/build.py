import json, sys
sys.path.insert(0, '.')
from cells_c import CELLS
nb = {"nbformat": 4, "nbformat_minor": 0,
      "metadata": {"accelerator": "GPU", "colab": {"provenance": [], "gpuType": "T4"},
                   "kernelspec": {"name": "python3", "display_name": "Python 3"}, "language_info": {"name": "python"}},
      "cells": []}
GUARD = ('import os\nif "SHOTS" not in globals() or "WORK" not in globals():\n'
         '    raise SystemExit("⚠️ Colab har glemt opsætningen (fx efter \'Sessionen gik ned\'). '
         'Klik i denne celle og vælg menuen Kørselstid → Kør før. Kør derefter denne celle igen.")\n\n')
seen_shots = False
for t, s in CELLS:
    if t == "code" and seen_shots:
        s = GUARD + s
    if t == "code" and "SEQUENCE = [s for" in s:
        seen_shots = True
    c = {"cell_type": t, "metadata": {}, "source": s.splitlines(True)}
    if t == "code": c.update(execution_count=None, outputs=[])
    nb["cells"].append(c)
json.dump(nb, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
print(len(CELLS), "celler")
