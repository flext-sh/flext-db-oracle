# AUTO-GENERATED FILE — Regenerate with: make check
"""Oracle database constants following unified class pattern.

This module provides Oracle-specific constants organized into nested classes
for connection configuration, query operations, data types, validation rules,
error messages, and performance tuning. The scalar namespace itself is owned
by ``_constants.values`` (ENFORCE-079 SSOT) and inherited through this facade.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from flext_cli import FlextCliConstants

from flext_db_oracle._constants import (
    FlextDbOracleConstantsBase,
    FlextDbOracleConstantsValues,
)


class FlextDbOracleConstants(FlextCliConstants):
    """Oracle database constants extending c foundation.

    Usage:
    ```python
    from flext_db_oracle import FlextDbOracleConstants

    port = FlextDbOracleConstants.DbOracle.DEFAULT_PORT
    query = FlextDbOracleConstants.DbOracle.TEST_QUERY
    ```
    """

    class DbOracle(
        FlextDbOracleConstantsBase,
        FlextDbOracleConstantsValues,
    ):
        """Oracle domain constants namespace with flat SSOT members.

        Database exceptions resolve through the driver at operation time.
        """


c = FlextDbOracleConstants
__all__: list[str] = ["FlextDbOracleConstants", "c"]
