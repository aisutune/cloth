#!/bin/bash
# girdi/portre.png gerekir (emb.py icindeki 'poly' o fotografa gore cizilmistir; yeni fotografta degistir)
set -e; cd /opt/pusula; mkdir -p out T pkg
gcc -O3 -march=native -shared -fPIC -o ras.so ras.c -lm
python3 mesh.py 2>/dev/null | tail -4          # 1 geometri
python3 emb.py                                  # 2 nakis
python3 uvw.py 2>&1 | grep "uv area"           # 3 UV + agirlik
cp jacket_uvw.npz jacket_uvw_v1.npz; cp trousers_uvw.npz trousers_uvw_v1.npz; python3 relax.py   # 4 agirlik duzeltme
python3 bake.py | grep sign                     # 5 doku
python3 posetest.py 2>/dev/null | grep "{" > T.log; python3 sheetT.py; cat T.log   # 6 SOL/SAG testleri
python3 pack.py | tail -1                       # 7 oyun dosyalari
rm -rf rt; for f in pkg/pusula_kiyafet/stream/*.y[dt]d; do dotnet ext/build/tool/bin/Release/net8.0/tool.dll dump "$f" rt; done; python3 verify.py | cut -c1-150   # 8 geri okuma
python3 views.py; python3 var.py >/dev/null 2>&1; python3 sheet.py; ls -la out   # 9 blueprint
