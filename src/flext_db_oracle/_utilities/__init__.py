# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Db Oracle. Utilities package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_db_oracle._utilities.base import FlextDbOracleUtilitiesBase
    from flext_db_oracle._utilities.db_oracle import FlextDbOracleUtilitiesDbOracle


__all__: tuple[str, ...] = (
    "FlextDbOracleUtilitiesBase",
    "FlextDbOracleUtilitiesDbOracle",
)

install_lazy_exports(
    __name__,
    globals(),
    {
        "FlextDbOracleUtilitiesBase": ".base",
        "FlextDbOracleUtilitiesDbOracle": ".db_oracle",
    },
    public_exports=__all__,
    deferred_members=("FlextDbOracleUtilitiesDbOracle",),
)
