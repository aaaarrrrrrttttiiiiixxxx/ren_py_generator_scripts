"""6. Изображения манифеста библии: фоны + матрица спрайтов.

Берёт ран из 03_build_workspace.py и повторяет стадию image-gen пайплайна
(GenerationPipeline._run_image_stage): ImageGenerationFlow → плейсхолдеры на
незакрытые позиции → сверка «манифест = диск».

Провайдер и ключ — константы. По текущему реестру для генерации нужны
IMAGE и IMAGE_EDIT, это только openai; у остальных провайдеров все позиции
уходят в плейсхолдеры без обращения к сети.

Путь рана можно передать аргументом; без аргумента берётся последний
собранный ран из .scripts/runs/.
"""
from __future__ import annotations

import base64
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

PROVIDER_ID = "zhipu"
API_KEY = "placeholder"
MASTER_KEY_B64 = base64.b64encode(b"\x00" * 32).decode("ascii")

SCRIPT_RUNS_ROOT = Path(__file__).resolve().parent / "runs"

from app.bible.schema import Bible
from app.config import Settings
from app.imagegen.flow import ImageGenerationFlow, apply_placeholders, reconcile_images
from app.llm.factory import create_client
from app.services.providers import get_provider


def _is_built(run_root: Path) -> bool:
    return (run_root / "trusted.json").is_file() and (
        run_root / "workspace" / "bible.json"
    ).is_file()


def _resolve_run_root(argument: str | None) -> Path | None:
    if argument:
        candidate = Path(argument)
        return candidate if _is_built(candidate) else None
    if not SCRIPT_RUNS_ROOT.is_dir():
        return None
    built = [path for path in SCRIPT_RUNS_ROOT.iterdir() if _is_built(path)]
    return max(built, key=lambda path: path.stat().st_mtime) if built else None


def main(argument: str | None = None) -> int:
    run_root = _resolve_run_root(argument)
    if run_root is None:
        print("[06] Ран не найден — запустите 03_build_workspace.py")
        return 1
    workspace = run_root / "workspace"
    bible = Bible.model_validate_json(
        (workspace / "bible.json").read_text(encoding="utf-8")
    )

    settings = Settings(master_key=MASTER_KEY_B64)
    client = create_client(get_provider(PROVIDER_ID), API_KEY, settings)
    try:
        result = ImageGenerationFlow(client, bible).run(workspace)
    finally:
        client.close()
    apply_placeholders(workspace, result)
    issues = reconcile_images(workspace, bible)

    placeholders = len(result.positions) - result.generated_count
    print(f"[06] Ран: {run_root.name} | провайдер: {PROVIDER_ID}")
    print(
        f"[06] Позиций: {len(result.positions)},"
        f" сгенерировано: {result.generated_count},"
        f" плейсхолдеров: {placeholders}"
    )
    for position in result.positions:
        reason = f" ({position.reason})" if position.reason else ""
        print(f"[06]   {position.path}: {position.status}{reason}")
    for issue in issues:
        print(f"[06]   {issue}")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else None))
