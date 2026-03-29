"""Depixelization backend using pip-installed depix."""

import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Optional


@dataclass
class DepixelizeResult:
    success: bool
    output_path: Optional[Path] = None
    error: Optional[str] = None


class DepixelizeProcessor:
    def __init__(self, upload_dir: Path, output_dir: Path):
        self.upload_dir = upload_dir
        self.output_dir = output_dir
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    async def process_image(self, image_path: Path) -> list[DepixelizeResult]:
        try:
            result = await self._depixelize(image_path)
            return [result]
        except Exception as e:
            return [DepixelizeResult(success=False, error=str(e))]

    async def _depixelize(self, image_path: Path) -> DepixelizeResult:
        from depixlib.functions import (
            drawRectangleMatches,
            findRectangleMatches,
            findRectangleSizeOccurences,
            findSameColorSubRectangles,
            removeMootColorRectangles,
        )
        from depixlib.LoadedImage import LoadedImage
        from depixlib.Rectangle import Rectangle

        try:
            output_name = f"depixelized_{uuid.uuid4().hex[:8]}.png"
            output_path = self.output_dir / output_name

            pixelated_image = LoadedImage(str(image_path))
            unpixelated_output = pixelated_image.getCopyOfLoadedPILImage()

            pixelated_rectangle = Rectangle(
                (0, 0), (pixelated_image.width - 1, pixelated_image.height - 1)
            )

            pixelated_sub_rectangles = findSameColorSubRectangles(
                pixelated_image, pixelated_rectangle
            )
            pixelated_sub_rectangles = removeMootColorRectangles(
                pixelated_sub_rectangles
            )
            rectange_size_occurences = findRectangleSizeOccurences(
                pixelated_sub_rectangles
            )

            matches = findRectangleMatches(
                rectange_size_occurences, pixelated_sub_rectangles, pixelated_image
            )
            result_image = drawRectangleMatches(unpixelated_output, matches)

            result_image.save(output_path)
            return DepixelizeResult(success=True, output_path=output_path)

        except Exception as e:
            return DepixelizeResult(success=False, error=str(e))

    def cleanup_upload(self, image_path: Path) -> None:
        try:
            image_path.unlink()
        except OSError:
            pass
