"""Routing tests for generate_kitchen_concept (no ComfyUI needed)."""
from unittest.mock import AsyncMock, patch

import pytest

from app.services import image_service
from app.services.workflows import NEGATIVE_PROMPT

_LAYOUT_NEGATIVE = f"{NEGATIVE_PROMPT}, U-shaped kitchen, island, single wall, galley"


@pytest.mark.asyncio
async def test_txt2img_receives_negative_prompt():
    queue = AsyncMock(return_value="prompt-1")
    with (
        patch.object(image_service, "_queue_comfyui_prompt", queue),
        patch.object(image_service, "_wait_for_result", AsyncMock(return_value=b"img")),
        patch.object(image_service, "save_image", AsyncMock(return_value="/outputs/a.jpg")),
    ):
        result = await image_service.generate_kitchen_concept(
            "s1", "kitchen interior design", negative_prompt=_LAYOUT_NEGATIVE
        )

    assert result["pipeline"] == "txt2img"
    workflow = queue.await_args.args[0]
    assert workflow["7"]["inputs"]["text"] == _LAYOUT_NEGATIVE


@pytest.mark.asyncio
async def test_client_photo_keeps_img2img_and_default_negative():
    queue = AsyncMock(return_value="prompt-1")
    with (
        patch.object(image_service, "_upload_image_to_comfyui", AsyncMock(return_value="ref.png")),
        patch.object(image_service, "_queue_comfyui_prompt", queue),
        patch.object(image_service, "_wait_for_result", AsyncMock(return_value=b"img")),
        patch.object(image_service, "save_image", AsyncMock(return_value="/outputs/a.jpg")),
    ):
        result = await image_service.generate_kitchen_concept(
            "s1", "kitchen interior design", client_image_b64="aGVsbG8=", negative_prompt=_LAYOUT_NEGATIVE
        )

    assert result["pipeline"] == "img2img"
    workflow = queue.await_args.args[0]
    assert workflow["7"]["inputs"]["text"] == NEGATIVE_PROMPT
