"""Write the generated OpenAPI specification to openapi.json."""
import json
from pathlib import Path

from main import app

out = Path(__file__).parent / "openapi.json"
out.write_text(json.dumps(app.openapi(), indent=2) + "\n")
print(f"Wrote {out.name} with {len(app.openapi()['paths'])} paths")
