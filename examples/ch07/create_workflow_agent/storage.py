from __future__ import annotations

import json
import uuid
from pathlib import Path


def save_report(
    result: dict,
    output_dir: Path | None = None,
    prefix: str = "report",
) -> Path:
    """保存 JSON，使用 uuid 后缀保证多次生成不覆盖。"""
    target_dir = output_dir or (Path(__file__).resolve().parent / "output")
    target_dir.mkdir(parents=True, exist_ok=True)

    while True:
        filename = f"{prefix}_{uuid.uuid4().hex}.json"
        path = target_dir / filename
        if not path.exists():
            break

    # x 模式：文件存在则报错，进一步防止并发覆盖
    with path.open("x", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    return path