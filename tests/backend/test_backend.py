# SPDX-FileCopyrightText: 2024 Alec Delaney, for Adafruit Industries
# SPDX-License-Identifier: MIT

"""Tests the backend functionality.

Author(s): Alec Delaney
"""

import pytest

import circfirm.backend


@pytest.mark.parametrize("version", ["8.0.0", "9.0.0-beta.2", "10.0.0-rc.1"])
@pytest.mark.parametrize("language", ["en_US", "zh_Latn_pinyin"])
def test_parse_firmware_info(version: str, language: str) -> None:
    """Parse release and prerelease filenames without fetching the firmware."""
    filename = f"adafruit-circuitpython-feather_m4_express-{language}-{version}.uf2"
    assert circfirm.backend.parse_firmware_info(filename) == (version, language)


@pytest.mark.parametrize(
    "filename",
    [
        "cannotparse",
        "adafruit-circuitpython-feather_m4_express-en_US-8.0.uf2",
        "adafruit-circuitpython-feather_m4_express-unknown-8.0.0.uf2",
    ],
)
def test_invalid_firmware_info(filename: str) -> None:
    """Reject malformed filenames, incomplete versions and unsupported languages."""
    with pytest.raises(ValueError, match="Firmware information"):
        circfirm.backend.parse_firmware_info(filename)
