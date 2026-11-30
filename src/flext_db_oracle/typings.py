# AUTO-GENERATED FILE — Regenerate with: make check
"""FLEXT DB Oracle Types.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from flext_cli import FlextCliTypes

from flext_db_oracle._typings import (
    FlextDbOracleTypesDbOracle,
    FlextDbOracleTypingsBase,
)


class FlextDbOracleTypes(
    FlextCliTypes, FlextDbOracleTypingsBase, FlextDbOracleTypesDbOracle
):
    """Public type facade inheriting its complete canonical owner."""


t = FlextDbOracleTypes

__all__: list[str] = ["FlextDbOracleTypes", "t"]
