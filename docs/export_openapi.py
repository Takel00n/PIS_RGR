"""Зберігає OpenAPI-специфікацію, яку FastAPI генерує з коду, у docs/openapi.yaml і docs/openapi.json."""
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from backend.app.main import app  # noqa: E402

spec = app.openapi()
(ROOT / "docs" / "openapi.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
(ROOT / "docs" / "openapi.yaml").write_text(
    yaml.safe_dump(spec, allow_unicode=True, sort_keys=False, default_flow_style=None, width=110), encoding="utf-8")
print(len(spec["paths"]), "шляхів збережено в docs/openapi.yaml")
