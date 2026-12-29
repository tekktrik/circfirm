# SPDX-FileCopyrightText: 2026 Alec Delaney
# SPDX-License-Identifier: MIT

"""Tests the core CLI functionality.

Author(s): Alec Delaney
"""

from unittest.mock import Mock

import pytest

import circfirm.backend.cache
import circfirm.cli

BOARD = "feather_m0_express"
LANGUAGE = "cs"
VERSION = "6.1.0"


def test_maybe_select_device_no_inputs() -> None:
    """Tests selecting a device when none where detected."""
    selected = circfirm.cli.maybe_select_device([], [])
    assert selected is None


@pytest.mark.parametrize("cached", [True, False])
def test_download_if_needed_cached(
    monkeypatch: pytest.MonkeyPatch, cached: bool
) -> None:
    """Download exactly once on a cache miss and never on a cache hit."""
    monkeypatch.setattr(
        circfirm.backend.cache, "is_downloaded", lambda _x, _y, _z: cached
    )
    download = Mock()
    monkeypatch.setattr(circfirm.backend.cache, "download_uf2", download)

    circfirm.cli.download_if_needed(BOARD, VERSION, LANGUAGE)

    if cached:
        download.assert_not_called()
    else:
        download.assert_called_once_with(BOARD, VERSION, LANGUAGE)


@pytest.mark.parametrize("cached", [True, False])
def test_download_if_needed_cached_no_internet(
    monkeypatch: pytest.MonkeyPatch,
    mock_no_internet: None,
    cached: bool,
) -> None:
    """Use a cached file offline and report a download failure otherwise."""
    monkeypatch.setattr(
        circfirm.backend.cache, "is_downloaded", lambda _x, _y, _z: cached
    )

    if cached:
        circfirm.cli.download_if_needed(BOARD, VERSION, LANGUAGE)
    else:
        with pytest.raises(SystemExit) as exc:
            circfirm.cli.download_if_needed(BOARD, VERSION, LANGUAGE)
        download_error = 4
        assert exc.value.code == download_error
