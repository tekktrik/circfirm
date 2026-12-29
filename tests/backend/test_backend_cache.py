# SPDX-FileCopyrightText: 2024 Alec Delaney, for Adafruit Industries
# SPDX-License-Identifier: MIT

"""Tests the backend cache functionality.

Author(s): Alec Delaney
"""

import pathlib
from unittest.mock import Mock

import pytest

import circfirm.backend.cache


def test_get_board_folder() -> None:
    """Tests getting UF2 information."""
    board_id = "feather_m4_express"
    board_path = circfirm.backend.cache.get_board_folder(board_id)
    expected_path = pathlib.Path(circfirm.UF2_ARCHIVE) / board_id
    assert board_path.resolve() == expected_path.resolve()


def test_get_uf2_filepath() -> None:
    """Tests getting the UF2 filepath."""
    board_id = "feather_m4_express"
    language = "en_US"
    version = "7.0.0"

    created_path = circfirm.backend.cache.get_uf2_filepath(
        "feather_m4_express", "7.0.0", "en_US"
    )
    expected_path = (
        pathlib.Path(circfirm.UF2_ARCHIVE)
        / board_id
        / f"adafruit-circuitpython-{board_id}-{language}-{version}.uf2"
    )
    assert created_path.resolve() == expected_path.resolve()


def test_download_uf2(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Cache exactly the bytes returned for the requested board and language."""
    monkeypatch.setattr(circfirm, "UF2_ARCHIVE", str(tmp_path))
    get = Mock(return_value=Mock(status_code=200, content=b"sample firmware"))
    monkeypatch.setattr(circfirm.backend.cache.requests, "get", get)
    board = "feather_m4_express"
    filename = "adafruit-circuitpython-feather_m4_express-fr-7.0.0.uf2"

    assert not circfirm.backend.cache.is_downloaded(board, "7.0.0", "fr")
    circfirm.backend.cache.download_uf2(board, "7.0.0", "fr")

    get.assert_called_once_with(
        f"https://downloads.circuitpython.org/bin/{board}/fr/{filename}"
    )
    assert (tmp_path / board / filename).read_bytes() == b"sample firmware"
    assert circfirm.backend.cache.is_downloaded(board, "7.0.0", "fr")
    assert not circfirm.backend.cache.is_downloaded(board, "7.0.0")


def test_failed_download_uf2(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Leave the cache untouched when the server rejects a request."""
    monkeypatch.setattr(circfirm, "UF2_ARCHIVE", str(tmp_path))
    get = Mock(return_value=Mock(status_code=404))
    monkeypatch.setattr(circfirm.backend.cache.requests, "get", get)
    board = "feather_m4_express"

    with pytest.raises(ConnectionError, match="Could not download"):
        circfirm.backend.cache.download_uf2(board, "junktext")

    assert not (tmp_path / board).exists()
    assert not circfirm.backend.cache.is_downloaded(board, "junktext")
