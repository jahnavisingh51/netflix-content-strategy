"""
Rewrite TMDL table files with correct partition = m syntax.
Correct form:
    partition PartitionName = m
        mode: import
        source =
            let ...
            in ...
"""
import re
from pathlib import Path

SM = Path(r"c:\Users\sjahn\Downloads\netflixdataproject\netflix-content-strategy\powerbi\Netflix Content Strategy.SemanticModel")
tables_dir = SM / "definition" / "tables"

for tmdl_file in sorted(tables_dir.glob("*.tmdl")):
    text = tmdl_file.read_text(encoding="utf-8")
    original = text

    # Step 1: Fix partition declaration: add "= m" if missing
    text = re.sub(
        r'(\tpartition [^\n=]+)(\n\t\tmode: import)',
        lambda m: (m.group(1) + " = m" + m.group(2))
                  if " = m" not in m.group(1) else m.group(0),
        text
    )

    # Step 2: Remove the "source\n\t\t\ttype: m\n\t\t\texpression =" lines
    # and replace with "source ="
    text = re.sub(
        r'\t\tsource\n\t\t\ttype: m\n\t\t\texpression =',
        '\t\tsource =',
        text
    )

    if text != original:
        tmdl_file.write_text(text, encoding="utf-8")
        print(f"Fixed: {tmdl_file.name}")
    else:
        print(f"No change: {tmdl_file.name}")

# Verify one
print("\nSample (BridgeCountry.tmdl tail):")
bc = (tables_dir / "BridgeCountry.tmdl").read_text(encoding="utf-8")
for line in bc.split("\n")[-20:]:
    print(repr(line))
