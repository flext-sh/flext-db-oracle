# AUTO-GENERATED FILE — Regenerate with: make check
"""Tests package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_tests import api, d, h, r, td, tf, tk, tm, x

    from flext_db_oracle import (
        DbOracleSettings,
        FlextDbOracleApi,
        FlextDbOracleClient,
        FlextDbOracleConfig,
        FlextDbOracleConstants,
        FlextDbOracleDispatcher,
        FlextDbOracleExceptions,
        FlextDbOracleModels,
        FlextDbOracleModelsConfig,
        FlextDbOracleProtocols,
        FlextDbOracleServiceBase,
        FlextDbOracleSettings,
        FlextDbOracleTypes,
        FlextDbOracleUtilities,
        FlextDbOracleVersion,
        config,
        db_oracle,
        e,
        main,
        settings,
    )
    from flext_db_oracle.services import (
        FlextDbOracleApiRuntime,
        FlextDbOracleApiRuntimeExecution,
        FlextDbOracleApiRuntimeIntrospection,
        FlextDbOracleApiRuntimeLifecycle,
        FlextDbOracleApiRuntimeState,
        FlextDbOracleServiceConnection,
        FlextDbOracleServicePlugin,
        FlextDbOracleServiceQuery,
        FlextDbOracleServices,
        FlextDbOracleServiceSchema,
        FlextDbOracleServiceSinger,
        FlextDbOracleServiceSqlBuilder,
    )
    from tests.base import TestsFlextDbOracleServiceBase, s
    from tests.constants import TestsFlextDbOracleConstants, c
    from tests.dependencies import (
        FlextExceptions,
        FlextTestsDocker,
        FlextTestsServiceBase,
        FlextTestsSettings,
    )
    from tests.models import TestsFlextDbOracleModels, m
    from tests.protocols import TestsFlextDbOracleProtocols, p
    from tests.settings import TestsFlextDbOracleSettings
    from tests.typings import TestsFlextDbOracleTypes, t
    from tests.utilities import TestsFlextDbOracleUtilities, u


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "DbOracleSettings": "flext_db_oracle",
    "FlextDbOracleApi": "flext_db_oracle",
    "FlextDbOracleApiRuntime": "flext_db_oracle.services",
    "FlextDbOracleApiRuntimeExecution": "flext_db_oracle.services",
    "FlextDbOracleApiRuntimeIntrospection": "flext_db_oracle.services",
    "FlextDbOracleApiRuntimeLifecycle": "flext_db_oracle.services",
    "FlextDbOracleApiRuntimeState": "flext_db_oracle.services",
    "FlextDbOracleClient": "flext_db_oracle",
    "FlextDbOracleConfig": "flext_db_oracle",
    "FlextDbOracleConstants": "flext_db_oracle",
    "FlextDbOracleDispatcher": "flext_db_oracle",
    "FlextDbOracleExceptions": "flext_db_oracle",
    "FlextDbOracleModels": "flext_db_oracle",
    "FlextDbOracleModelsConfig": "flext_db_oracle",
    "FlextDbOracleProtocols": "flext_db_oracle",
    "FlextDbOracleServiceBase": "flext_db_oracle",
    "FlextDbOracleServiceConnection": "flext_db_oracle.services",
    "FlextDbOracleServicePlugin": "flext_db_oracle.services",
    "FlextDbOracleServiceQuery": "flext_db_oracle.services",
    "FlextDbOracleServiceSchema": "flext_db_oracle.services",
    "FlextDbOracleServiceSinger": "flext_db_oracle.services",
    "FlextDbOracleServiceSqlBuilder": "flext_db_oracle.services",
    "FlextDbOracleServices": "flext_db_oracle.services",
    "FlextDbOracleSettings": "flext_db_oracle",
    "FlextDbOracleTypes": "flext_db_oracle",
    "FlextDbOracleUtilities": "flext_db_oracle",
    "FlextDbOracleVersion": "flext_db_oracle",
    "FlextExceptions": ".dependencies",
    "FlextTestsDocker": ".dependencies",
    "FlextTestsServiceBase": ".dependencies",
    "FlextTestsSettings": ".dependencies",
    "TestsFlextDbOracleConstants": ".constants",
    "TestsFlextDbOracleModels": ".models",
    "TestsFlextDbOracleProtocols": ".protocols",
    "TestsFlextDbOracleServiceBase": ".base",
    "TestsFlextDbOracleSettings": ".settings",
    "TestsFlextDbOracleTypes": ".typings",
    "TestsFlextDbOracleUtilities": ".utilities",
    "api": "flext_tests",
    "c": ".constants",
    "config": "flext_db_oracle",
    "d": "flext_tests",
    "db_oracle": "flext_db_oracle",
    "e": "flext_db_oracle",
    "h": "flext_tests",
    "m": ".models",
    "main": "flext_db_oracle",
    "p": ".protocols",
    "r": "flext_tests",
    "s": ".base",
    "settings": "flext_db_oracle",
    "t": ".typings",
    "td": "flext_tests",
    "tf": "flext_tests",
    "tk": "flext_tests",
    "tm": "flext_tests",
    "u": ".utilities",
    "x": "flext_tests",
}
__all__ = (
    "DbOracleSettings",
    "FlextDbOracleApi",
    "FlextDbOracleApiRuntime",
    "FlextDbOracleApiRuntimeExecution",
    "FlextDbOracleApiRuntimeIntrospection",
    "FlextDbOracleApiRuntimeLifecycle",
    "FlextDbOracleApiRuntimeState",
    "FlextDbOracleClient",
    "FlextDbOracleConfig",
    "FlextDbOracleConstants",
    "FlextDbOracleDispatcher",
    "FlextDbOracleExceptions",
    "FlextDbOracleModels",
    "FlextDbOracleModelsConfig",
    "FlextDbOracleProtocols",
    "FlextDbOracleServiceBase",
    "FlextDbOracleServiceConnection",
    "FlextDbOracleServicePlugin",
    "FlextDbOracleServiceQuery",
    "FlextDbOracleServiceSchema",
    "FlextDbOracleServiceSinger",
    "FlextDbOracleServiceSqlBuilder",
    "FlextDbOracleServices",
    "FlextDbOracleSettings",
    "FlextDbOracleTypes",
    "FlextDbOracleUtilities",
    "FlextDbOracleVersion",
    "FlextExceptions",
    "FlextTestsDocker",
    "FlextTestsServiceBase",
    "FlextTestsSettings",
    "TestsFlextDbOracleConstants",
    "TestsFlextDbOracleModels",
    "TestsFlextDbOracleProtocols",
    "TestsFlextDbOracleServiceBase",
    "TestsFlextDbOracleSettings",
    "TestsFlextDbOracleTypes",
    "TestsFlextDbOracleUtilities",
    "api",
    "c",
    "config",
    "d",
    "db_oracle",
    "e",
    "h",
    "m",
    "main",
    "p",
    "r",
    "s",
    "settings",
    "t",
    "td",
    "tf",
    "tk",
    "tm",
    "u",
    "x",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
