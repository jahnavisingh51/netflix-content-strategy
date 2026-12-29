"""
Download Analysis Services DLLs from NuGet for horizun-pbi-mcp.
These are Microsoft binaries — not redistributable, downloaded locally only.
"""
import os, zipfile, io, urllib.request, json
import horizun_pbi_mcp

pkg_dir = os.path.dirname(horizun_pbi_mcp.__file__)
manifest_path = os.path.join(pkg_dir, "completado", "libs_manifest.json")
libs_dir = os.path.join(pkg_dir, "libs")
os.makedirs(libs_dir, exist_ok=True)

with open(manifest_path) as f:
    manifest = json.load(f)

for pkg in manifest["packages"]:
    url = pkg["url"]
    pkg_id = pkg["id"]
    size_kb = pkg["bytes"] // 1024
    print(f"Downloading {pkg_id} ({size_kb} KB)...")
    req = urllib.request.Request(url, headers={"User-Agent": "horizun-setup/2.2.1"})
    with urllib.request.urlopen(req, timeout=180) as r:
        data = r.read()
    print(f"  Got {len(data)//1024} KB")
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        for name in zf.namelist():
            if name.lower().endswith(".dll") and ("lib/net45/" in name) and name.count("/") == 2:
                dll_name = os.path.basename(name)
                target = os.path.join(libs_dir, dll_name)
                with zf.open(name) as src:
                    content = src.read()
                with open(target, "wb") as dst:
                    dst.write(content)
                print(f"  -> {dll_name} ({len(content)//1024} KB)")

print("\nFinal libs/:")
for fname in sorted(os.listdir(libs_dir)):
    fpath = os.path.join(libs_dir, fname)
    print(f"  {fname}: {os.path.getsize(fpath)//1024} KB")
print("\nDone.")
