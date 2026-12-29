import horizun_pbi_mcp, os

pkg_dir = os.path.dirname(horizun_pbi_mcp.__file__)
path = os.path.join(pkg_dir, "pbip", "table_from_file.py")
with open(path, encoding="utf-8") as fh:
    src = fh.read()

# Find the TMDL block writer
idx = src.find("def _tmdl_tabla(")
if idx < 0:
    idx = src.find("def _tmdl")
if idx < 0:
    idx = src.find("tmdl")
print(src[idx:idx+2000])
