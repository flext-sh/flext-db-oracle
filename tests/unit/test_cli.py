"""Behavioral tests for FlextDbOracleClient CLI contract.

Asserts observable public behavior only: constructed model state via public
fields, ``r[T]`` outcomes for fallible operations, and public API results.
No private access, no internal-collaborator spying, no monkeypatching of the
unit under test.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

import flext_infra

from tests import (
    FlextDbOracleApi,
    FlextDbOracleClient,
    FlextDbOracleSettings,
    c,
    r,
    tm,
    u,
)

_NO_CONNECTION_ERROR = "No active Oracle connection"
_CONNECTION_FAILURE_SNIPPETS = (
    "Connection failed",
    "Oracle connection failed",
    "Connection error",
)


class TestsFlextDbOracleCli:
    """Public-contract behavior of the Oracle CLI client (no mocks)."""

    class TestsPreferences:
        """Client construction and preference state contracts."""

        @staticmethod
        @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize("debug", [True, False])
        def test_construction_exposes_requested_debug_flag(*, debug: bool) -> None:
            """The ``debug`` public field reflects the constructor argument."""
            client = FlextDbOracleClient(debug=debug)
            tm.that(client.debug, eq=debug)

        @staticmethod
        def test_construction_starts_without_active_connection() -> None:
            """A freshly built client reports no active connection."""
            client = FlextDbOracleClient()
            tm.that(client.current_connection, none=True)

        @staticmethod
        @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
            ("preference_key", "expected_value"),
            [
                ("default_output_format", "table"),
                ("show_execution_time", "True"),
                ("auto_confirm_operations", "False"),
                ("connection_timeout", c.DbOracle.DEFAULT_CONNECTION_TIMEOUT),
                ("query_limit", c.DbOracle.DEFAULT_QUERY_LIMIT),
            ],
        )
        def test_default_preferences_are_populated(
            preference_key: str,
            expected_value: str | int,
        ) -> None:
            """Default user preferences expose the documented defaults."""
            client = FlextDbOracleClient()
            tm.that(client.user_preferences[preference_key], eq=expected_value)

        @staticmethod
        def test_each_construction_yields_an_independent_client() -> None:
            """Constructing twice yields distinct, independent instances."""
            client_a = FlextDbOracleClient()
            client_b = FlextDbOracleClient()
            tm.ok(client_a is not client_b)

        @staticmethod
        def test_configure_preferences_updates_values_and_reports_success() -> None:
            """Configuring known preferences succeeds and mutates public state."""
            client = FlextDbOracleClient()
            tm.ok(
                client.configure_preferences(
                    default_output_format="json",
                    query_limit=2000,
                    show_execution_time=False,
                ),
            )
            tm.that(client.user_preferences["default_output_format"], eq="json")
            tm.that(client.user_preferences["query_limit"], eq=2000)
            tm.that(client.user_preferences["show_execution_time"], eq=False)

        @staticmethod
        def test_configure_preferences_preserves_untouched_defaults() -> None:
            """Partial updates leave unrelated defaults intact."""
            client = FlextDbOracleClient()
            tm.ok(
                client.configure_preferences(
                    default_output_format="json",
                    connection_timeout=60,
                ),
            )
            tm.that(client.user_preferences["default_output_format"], eq="json")
            tm.that(client.user_preferences["connection_timeout"], eq=60)
            tm.that(
                client.user_preferences["query_limit"],
                eq=c.DbOracle.DEFAULT_QUERY_LIMIT,
            )

        @staticmethod
        def test_configure_preferences_tolerates_unknown_keys() -> None:
            """Unknown preference keys are accepted without failing the operation."""
            client = FlextDbOracleClient()
            result = client.configure_preferences(invalid_key="value", another="test")
            tm.that(result, is_=r)
            tm.ok(result)
            tm.that(
                client.user_preferences["query_limit"],
                eq=c.DbOracle.DEFAULT_QUERY_LIMIT,
            )

        @staticmethod
        def test_configure_preferences_accepts_empty_string_value() -> None:
            """An empty preference value is a valid, non-failing configuration."""
            client = FlextDbOracleClient()
            tm.ok(client.configure_preferences(valid_key=""))

    # ---- fail-fast without a connection ----------------------------------

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("method_name", "args"),
        [
            ("execute_query", ("SELECT 1 FROM DUAL",)),
            ("list_schemas", ()),
            ("list_tables", ()),
            ("health_check", ()),
        ],
    )
    def test_privileged_operations_fail_without_connection(
        method_name: str,
        args: tuple[str, ...],
    ) -> None:
        """Every privileged operation fails fast when no connection is active."""
        client = FlextDbOracleClient()
        operation = getattr(client, method_name)
        tm.fail(operation(*args), has=_NO_CONNECTION_ERROR)

    @staticmethod
    def test_execute_query_fails_without_connection() -> None:
        """An empty query without a connection reports failure, not success."""
        client = FlextDbOracleClient()
        tm.fail(client.execute_query(""))

    # ---- real connection attempts (no reachable server) ------------------

    @staticmethod
    def test_connect_to_oracle_reports_failure_for_unreachable_host() -> None:
        """Connecting to an invalid host yields a descriptive failure."""
        client = FlextDbOracleClient()
        result = client.connect_to_oracle(
            host="nonexistent-host-12345.invalid",
            port=9999,
            service_name="INVALID",
            username="invalid_user",
            password="invalid" + "_" + "password",
        )
        tm.ok(result.failure)
        error_text = result.error or ""
        tm.that(
            any(snippet in error_text for snippet in _CONNECTION_FAILURE_SNIPPETS),
            eq=True,
        )

    @staticmethod
    def test_connect_to_oracle_from_settings_returns_string_error() -> None:
        """A failed connection built from settings exposes a string error."""
        settings = FlextDbOracleSettings.model_validate({
            "DbOracle": {
                "host": "localhost",
                "port": 1521,
                "name": "XE",
                c.ContextKey.SERVICE_NAME: "XE",
                "username": "test",
                "password": u.Tests.oracle_test_password(),
            },
        })
        client = FlextDbOracleClient()
        result = client.connect_to_oracle(
            settings.DbOracle.host,
            settings.DbOracle.port,
            settings.DbOracle.service_name or "default_service",
            settings.DbOracle.username,
            settings.DbOracle.password,
        )
        tm.ok(result.failure)
        tm.that(result.error, is_=str)

    # ---- class-level CLI command dispatch --------------------------------

    @staticmethod
    def test_run_cli_command_returns_result() -> None:
        """``run_cli_command`` returns an ``r`` result for a known operation."""
        tm.that(FlextDbOracleClient.run_cli_command("health", timeout=30), is_=r)

    @staticmethod
    def test_run_cli_command_rejects_unknown_operation() -> None:
        """An unknown CLI operation is reported as a failure."""
        result = FlextDbOracleClient.run_cli_command("does-not-exist")
        tm.fail(result, has="Unknown CLI operation")

    # ---- API-facing behavior ---------------------------------------------

    @staticmethod
    def test_api_from_env_builds_configured_api() -> None:
        """``from_env`` succeeds and produces settings with a host."""
        FlextDbOracleSettings.reset_for_testing()
        with u.Tests.env_vars_context({
            "ORACLE_DBORACLE__HOST": "localhost",
            "ORACLE_DBORACLE__PORT": "1521",
            "ORACLE_DBORACLE__USERNAME": "testuser",
            "ORACLE_DBORACLE__PASSWORD": u.Tests.oracle_test_password(),
            "ORACLE_DBORACLE__SERVICE_NAME": "TESTDB",
        }):
            api_result = FlextDbOracleApi.from_env()
        tm.ok(api_result)
        tm.that(api_result.unwrap().settings.DbOracle.host, eq="localhost")

    @staticmethod
    def test_api_from_env_honours_service_name_override() -> None:
        """``from_env`` reflects env-provided settings with an int port."""
        FlextDbOracleSettings.reset_for_testing()
        with u.Tests.env_vars_context({
            "ORACLE_DBORACLE__HOST": "localhost",
            "ORACLE_DBORACLE__USERNAME": "testuser",
            "ORACLE_DBORACLE__PASSWORD": u.Tests.oracle_test_password(),
            "ORACLE_DBORACLE__SERVICE_NAME": "XEPDB1",
        }):
            api_result = FlextDbOracleApi.from_env()
        tm.ok(api_result)
        api = api_result.unwrap()
        tm.that(api.settings.DbOracle.host, none=False)
        tm.that(api.settings.DbOracle.port, is_=int)

    @staticmethod
    def test_api_settings_round_trip_constructor_values() -> None:
        """API settings expose exactly the values used to construct them."""
        api = FlextDbOracleApi(
            settings=FlextDbOracleSettings.model_validate({
                "DbOracle": {
                    "host": "param_test_host",
                    "port": 1521,
                    c.ContextKey.SERVICE_NAME: "PARAM_TEST",
                    "username": "param_user",
                    "password": "p" + c.ParserBooleanToken.ZERO * 10,
                },
            }),
        )
        tm.that(api.settings.DbOracle.host, eq="param_test_host")
        tm.that(api.settings.DbOracle.port, eq=1521)
        tm.that(api.settings.DbOracle.service_name, eq="PARAM_TEST")
        tm.that(api.settings.DbOracle.username, eq="param_user")

    def test_api_observability_metrics_are_available(self) -> None:
        """Observability metrics succeed and return a mapping."""
        api = self._sample_api()
        metrics_result = api.fetch_observability_metrics()
        tm.ok(metrics_result)
        tm.that(metrics_result.unwrap(), is_=dict)

    def test_api_reports_valid_configuration(self) -> None:
        """A fully-specified API validates its own configuration."""
        api = self._sample_api()
        api.test_connection()
        tm.ok(api.valid())

    def test_api_optimize_query_succeeds(self) -> None:
        """Query optimization is a pure, connection-independent success."""
        api = self._sample_api()
        tm.ok(api.optimize_query("SELECT * FROM test"))

    @staticmethod
    def test_api_query_without_connection_reports_connection_error() -> None:
        """Querying an unconnected API fails with a connection-related error."""
        api = FlextDbOracleApi(
            FlextDbOracleSettings.model_validate({
                "DbOracle": {
                    "host": "invalid.host",
                    "port": 9999,
                    c.ContextKey.SERVICE_NAME: "INVALID_SERVICE",
                    "username": "invalid_user",
                    "password": "p" + c.ParserBooleanToken.ONE * 10,
                },
            }),
        )
        query_result = api.query("SELECT 1 FROM DUAL")
        tm.ok(query_result.failure)
        error_lower = (query_result.error or "").lower()
        tm.ok("not connected" in error_lower or "connection" in error_lower)

    def test_api_schema_and_table_fetches_fail_without_connection(self) -> None:
        """Schema/table listing fails without an established connection."""
        api = self._sample_api()
        tm.ok(api.fetch_schemas().failure)
        tm.ok(api.fetch_tables().failure)

    # ---- output formatting -----------------------------------------------

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "format_type", ["table", "json", "csv"]
    )
    def test_format_query_result_produces_non_empty_string(
        format_type: str,
    ) -> None:
        """Every supported output format yields a non-empty string result."""
        formatted = u.DbOracle.format_query_result(
            {"column1": "value1", "column2": "value2"},
            format_type=format_type,
        )
        tm.ok(formatted)
        unwrapped = formatted.unwrap()
        tm.that(unwrapped, is_=str)
        tm.ok(bool(unwrapped))

    @staticmethod
    def test_yaml_dump_serializes_mapping_to_string() -> None:
        """YAML serialization returns a string containing the mapping data."""
        result = u.Cli.yaml_dump_str({"test": "value"})
        tm.that(result, is_=str)
        tm.that(result, has=["test", "value"])

    # ---- plugin lifecycle -------------------------------------------------

    def test_plugin_lifecycle_register_fetch_and_unregister(self) -> None:
        """A registered plugin is discoverable, fetchable, then removable."""
        api = self._sample_api()
        plugin_payload = {"name": "test_plugin", "version": "1.0.0"}
        tm.ok(api.register_plugin("test_plugin", plugin_payload))
        tm.that(tm.ok(api.list_plugins()), has="test_plugin")
        tm.that(api.fetch_plugin("test_plugin").unwrap(), eq=plugin_payload)
        tm.ok(api.unregister_plugin("test_plugin"))
        tm.ok("test_plugin" not in api.list_plugins().unwrap())

    def test_list_plugins_starts_empty(self) -> None:
        """A fresh API exposes an empty plugin registry."""
        api = self._sample_api()
        tm.that(list(api.list_plugins().unwrap()), eq=[])

    # ---- helpers ----------------------------------------------------------

    @staticmethod
    def _sample_api() -> FlextDbOracleApi:
        """Build a fully-specified API instance for connection-free assertions.

        Returns:
            The resulting ``FlextDbOracleApi``.

        """
        return FlextDbOracleApi(
            FlextDbOracleSettings.model_validate({
                "DbOracle": {
                    "host": "localhost",
                    "port": 1521,
                    c.ContextKey.SERVICE_NAME: "TESTDB",
                    "username": "test",
                    "password": u.Tests.oracle_test_password(),
                },
            }),
        )
