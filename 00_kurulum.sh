#!/bin/bash
# Ortami kurar. Ubuntu 24.04 + Python 3.13. Klasor: /opt/pusula
set -e; cd /opt/pusula
apt-get update -qq; apt-get install -y -qq dotnet-sdk-8.0 libopengl0 libglu1-mesa imagemagick gcc git >/dev/null
pip install --break-system-packages -q bpy pymeshlab trimesh lxml scikit-image scipy opencv-python-headless cairocffi networkx shapely rtree pillow
mkdir -p ext/build ext/refs/pack/xml; cd ext
[ -d CodeWalker ] || git clone -q --depth 1 https://github.com/dexyfex/CodeWalker
[ -d SharpDX ] || { git clone -q --depth 1 --filter=blob:none --sparse https://github.com/sharpdx/SharpDX; (cd SharpDX; git sparse-checkout set Source/SharpDX Source/SharpDX.Mathematics); }
cp -r ../donusturucu/* build/; (cd build/tool; dotnet build -c Release -v q 2>&1 | grep -E "error|Error" | sort -u)
# Referans: kendi oyunundan CodeWalker ile disari aktarilan .ydd dosyalari en temizidir. Burada acik bir GitHub paketi kullanilir.
cd refs/pack; [ -d a ] || GIT_TERMINAL_PROMPT=0 git clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/Zerofour04/FiveM-ClothingPack a
(cd a; git -c gc.auto=0 checkout HEAD -- 'stream/mp_m_freemode_01^jbib_007_u.ydd' 'stream/mp_m_freemode_01_mp_m_battle^jbib_014_u.ydd' 'stream/mp_m_freemode_01^lowr_001_r.ydd')
for f in a/stream/*.ydd; do dotnet ../../build/tool/bin/Release/net8.0/tool.dll dump "$f" xml; done; ls xml
