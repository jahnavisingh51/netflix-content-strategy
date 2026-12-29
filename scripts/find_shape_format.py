import horizun_pbi_mcp, os

pkg_dir = os.path.dirname(horizun_pbi_mcp.__file__)

for root, dirs, files in os.walk(pkg_dir):
    for f in files:
        if f != 'visual_factory.py': continue
        path = os.path.join(root, f)
        with open(path, encoding='utf-8', errors='ignore') as fh:
            content = fh.read()
        
        idx = content.find('def _build_textbox(')
        print(content[idx:idx+2500])
