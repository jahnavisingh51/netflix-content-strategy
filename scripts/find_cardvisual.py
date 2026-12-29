import horizun_pbi_mcp, os

pkg_dir = os.path.dirname(horizun_pbi_mcp.__file__)

for root, dirs, files in os.walk(pkg_dir):
    for f in files:
        if not f.endswith('.py'): continue
        path = os.path.join(root, f)
        try:
            with open(path, encoding='utf-8', errors='ignore') as fh:
                content = fh.read()
            if 'cardVisual' in content and ('callout' in content.lower() or 'value_color' in content or 'value_font' in content):
                print(f'\n=== {os.path.basename(path)} ===')
                for kw in ['callout', 'value_color', 'value_font', 'cardVisual']:
                    idx = content.find(kw)
                    if idx >= 0:
                        print(f'  [{kw}] ...')
                        print(content[max(0,idx-50):idx+400])
                        print()
        except: pass
