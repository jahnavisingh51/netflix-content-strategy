"""
Install PBIR schemas for horizun-pbi-mcp.
These are JSON schemas published by Microsoft — downloaded and cached locally.
"""
from horizun_pbi_mcp.completado import _instalador
result = _instalador("pbir_schemas")([])
print("Schema install result:", result)
