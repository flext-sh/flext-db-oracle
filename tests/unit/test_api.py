"""Behavioral contract tests for the public FlextDbOracleApi facade.

Every test exercises OBSERVABLE public behavior only: return values, the
``r[T]`` success/failure outcome, public model state, raised exceptions, and
documented error messages. No private attributes, internal-collaborator
spying, monkeypatching of the unit under test, or line-coverage pokes.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence

import flext_infra

from tests import FlextDbOracleApi, FlextDbOracleSettings, c, p, t, tm


class TestsFlextDbOracleApi:
    """Public-contract behavior of the Oracle API facade (no mocks, no internals)."""

    @staticmethod
    def _settings(
        host: str = "127.0.0.1",
        service_name: str = "TEST",
    ) -> FlextDbOracleSettings:
        """Build an unreachable-but-valid settings value for offline behavior.

        Returns:
            The resulting ``FlextDbOracleSettings``.

        """
        return FlextDbOracleSettings.model_validate({
            "DbOracle": {
                "host": host,
                "port": 19999,
                c.ContextKey.SERVICE_NAME: service_name,
                "username": "test_user",
                "password": "p" + c.ParserBooleanToken.ZERO * 12,
                "timeout": 1,
            },
        })

    @flext_infra.FlextInfraTestRunner.nodes.fixture
    def settings(self) -> FlextDbOracleSettings:
        """Typed Oracle settings pointing at an unreachable local endpoint.

        Returns:
            The resulting ``FlextDbOracleSettings``.

        """
        return self._settings()

    @flext_infra.FlextInfraTestRunner.nodes.fixture
    @staticmethod
    def api(settings: FlextDbOracleSettings) -> FlextDbOracleApi:
        """Return a fresh, disconnected API instance under test."""
        return FlextDbOracleApi(settings)

    @staticmethod
    def test_construction_exposes_settings_and_starts_disconnected(
        settings: FlextDbOracleSettings,
    ) -> None:
        """A new API returns its settings unchanged and reports disconnected."""
        api = FlextDbOracleApi(settings)
        tm.that(api.settings, eq=settings)
        tm.fail(api.connected())
        tm.that(api.connection, none=True)

    @staticmethod
    def test_settings_fields_are_readable_through_public_property(
        api: FlextDbOracleApi,
    ) -> None:
        """Public settings expose the exact configured field values."""
        tm.that(api.settings.DbOracle.host, eq="127.0.0.1")
        tm.that(api.settings.DbOracle.port, eq=19999)
        tm.that(api.settings.DbOracle.service_name, eq="TEST")
        tm.that(api.settings.DbOracle.username, eq="test_user")

    @staticmethod
    def test_from_config_returns_configured_instance(
        settings: FlextDbOracleSettings,
    ) -> None:
        """from_config builds an independent API bound to the given settings."""
        api = FlextDbOracleApi.from_config(settings)
        tm.that(api, is_=FlextDbOracleApi)
        tm.that(api.settings, eq=settings)

    @staticmethod
    def test_valid_true_for_well_formed_settings(api: FlextDbOracleApi) -> None:
        """valid() is True when port and service name satisfy the contract."""
        tm.ok(api.valid())

    @staticmethod
    def _is_runtime(candidate: p.Base) -> bool:
        """Report structural conformance without a type-narrowed argument.

        Returns:
            The resulting ``bool``.

        """
        return isinstance(candidate, p.DbOracle.Runtime)

    def test_api_satisfies_its_own_runtime_protocol(
        self,
        api: FlextDbOracleApi,
    ) -> None:
        """The real facade structurally satisfies its own declared Runtime protocol."""
        tm.ok(self._is_runtime(api))
        tm.ok(api.valid())

    @staticmethod
    def test_url_derived_service_name_is_uppercased() -> None:
        """from_url normalizes the parsed service name to upper case."""
        result = FlextDbOracleApi.from_url("oracle://user:pass@host:1521/service")
        tm.ok(result)
        api = result.value
        tm.that(api.settings.DbOracle.host, eq="host")
        tm.that(api.settings.DbOracle.port, eq=1521)
        tm.that(api.settings.DbOracle.service_name, eq="SERVICE")
        tm.that(api.settings.DbOracle.username, eq=c.ContextScope.USER)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "bad_url", ["invalid://not-oracle", "://x", "oracle://"]
    )
    def test_from_url_rejects_malformed_urls(bad_url: str) -> None:
        """from_url yields a failure carrying an explanatory error for bad input."""
        result = FlextDbOracleApi.from_url(bad_url)
        tm.fail(result)
        tm.that(result.error, none=False)

    @staticmethod
    def test_from_env_missing_credentials_reports_required_password() -> None:
        """from_env fails clearly when no password is configured in the env."""
        result = FlextDbOracleApi.from_env("NONEXISTENT_PREFIX_")
        error = tm.fail(result)
        tm.ok("password is required" in error)

    @staticmethod
    def test_to_dict_exposes_state_and_hides_password(
        api: FlextDbOracleApi,
    ) -> None:
        """to_dict reports settings/connected/plugin_count and never the password."""
        result = api.to_dict()
        state = result.root
        tm.ok("settings" in state)
        tm.ok("connected" in state)
        tm.ok("plugin_count" in state)
        settings_dump = state["settings"]
        match settings_dump:
            case dict():
                pass
            case _:
                tm.reject()
        db_dump = settings_dump["DbOracle"]
        match db_dump:
            case dict():
                pass
            case _:
                tm.reject()
        tm.ok("password" not in db_dump)
        tm.that(db_dump["host"], eq="127.0.0.1")
        tm.that(state["connected"], eq=api.connected())
        tm.that(state["plugin_count"], eq=0)

    @staticmethod
    def test_to_dict_plugin_count_tracks_registrations(
        api: FlextDbOracleApi,
    ) -> None:
        """plugin_count in to_dict reflects the number of registered plugins."""
        api.register_plugin("one", {"name": "one"})
        api.register_plugin("two", {"name": "two"})
        tm.that(api.to_dict()["plugin_count"], eq=2)

    @staticmethod
    def test_repr_reports_host_and_disconnected_status(
        api: FlextDbOracleApi,
    ) -> None:
        """Rendered repr shows the host and the current disconnected status."""
        tm.that(repr(api), eq="FlextDbOracleApi(host=127.0.0.1, status=disconnected)")

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        c.ContextScope.OPERATION,
        [
            c.HandlerMode.QUERY,
            "query_one",
            "execute_sql",
            "fetch_schemas",
            "fetch_tables",
            "fetch_columns",
            "test_connection",
        ],
    )
    def test_operations_fail_gracefully_when_not_connected(
        api: FlextDbOracleApi,
        operation: str,
    ) -> None:
        """Every data operation returns a failure mentioning the missing connection."""
        calls: Mapping[str, Callable[[], p.Result[bool]]] = {
            c.HandlerMode.QUERY: lambda: api.query("SELECT 1 FROM DUAL").map(
                lambda _: True
            ),
            "query_one": lambda: api.query_one("SELECT 1 FROM DUAL").map(
                lambda _: True,
            ),
            "execute_sql": lambda: api.execute_sql("CREATE TABLE t (id NUMBER)").map(
                lambda _: True,
            ),
            "fetch_schemas": lambda: api.fetch_schemas().map(lambda _: True),
            "fetch_tables": lambda: api.fetch_tables().map(lambda _: True),
            "fetch_columns": lambda: api.fetch_columns("test_table").map(
                lambda _: True,
            ),
            "test_connection": lambda: api.test_connection().map(lambda _: True),
        }
        result = calls[operation]()
        error = tm.fail(result)
        tm.ok("connect" in error.lower())

    @staticmethod
    def test_disconnect_is_idempotent_when_never_connected(
        api: FlextDbOracleApi,
    ) -> None:
        """Disconnect on a fresh instance succeeds (no error) and is safe to repeat."""
        tm.ok(api.disconnect())
        tm.ok(api.disconnect())

    @staticmethod
    def test_transaction_reports_status_without_connection(
        api: FlextDbOracleApi,
    ) -> None:
        """transaction() succeeds and reports the disconnected transaction state."""
        result = api.transaction()
        tm.ok(result)
        tm.that(result.value["connected"], eq=api.connected())
        tm.that(result.value["transaction_available"], eq=True)

    @staticmethod
    def test_context_manager_raises_when_connection_fails(
        api: FlextDbOracleApi,
    ) -> None:
        """Entering the context on an unreachable host raises RuntimeError."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(RuntimeError), api:
            pass

    @staticmethod
    def test_exit_without_enter_does_not_raise(api: FlextDbOracleApi) -> None:
        """__exit__ cleans up gracefully even if the connection was never opened."""
        api.__exit__(None, None, None)
        tm.fail(api.connected())

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("raw", "expected"),
        [
            ("  SELECT   *   FROM   test  ", "SELECT * FROM test"),
            ("SELECT\n\nid,\n\nname\n\nFROM\n\nusers", "SELECT id, name FROM users"),
            ("SELECT\t\t*\tFROM\t\temployees", "SELECT * FROM employees"),
            ("", ""),
            ("INVALID SQL SYNTAX HERE", "INVALID SQL SYNTAX HERE"),
        ],
    )
    def test_optimize_query_collapses_whitespace(
        api: FlextDbOracleApi,
        raw: str,
        expected: str,
    ) -> None:
        """optimize_query normalizes runs of whitespace to single spaces."""
        result = api.optimize_query(raw)
        tm.ok(result, eq=expected)

    class TestsIntrospection:
        """Offline metrics, schema, plugin, and SQL contracts."""

        @staticmethod
        def test_observability_metrics_available_offline(
            api: FlextDbOracleApi,
        ) -> None:
            """fetch_observability_metrics returns metrics without a connection."""
            result = api.fetch_observability_metrics()
            tm.ok(result)
            tm.that(result.value, none=False)

        @staticmethod
        @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
            "singer_type",
            ["string", "integer", "number", "boolean", "date-time"],
        )
        def test_convert_singer_type_yields_oracle_type(
            api: FlextDbOracleApi,
            singer_type: str,
        ) -> None:
            """convert_singer_type maps each Singer type to a non-empty Oracle type."""
            result = api.convert_singer_type(singer_type)
            tm.ok(result)
            tm.that(result.value, is_=str)
            tm.ok(len(result.value) > 0)

        @staticmethod
        def test_map_singer_schema_returns_mapping_for_valid_schema(
            api: FlextDbOracleApi,
        ) -> None:
            """map_singer_schema returns an Oracle column mapping for a valid schema."""
            schema: t.JsonMapping = {
                "type": "object",
                "properties": {
                    "id": {"type": "integer"},
                    "name": {"type": "string", "maxLength": 100},
                },
                "required": ["id", "name"],
            }
            result = api.map_singer_schema(schema)
            tm.ok(result)
            tm.that(result.value, is_=dict)

        @staticmethod
        def test_list_plugins_empty_by_default(api: FlextDbOracleApi) -> None:
            """A fresh API lists no plugins."""
            result = api.list_plugins()
            tm.ok(result)
            tm.that(result.value, empty=True)

        @staticmethod
        def test_plugin_register_fetch_list_unregister_roundtrip(
            api: FlextDbOracleApi,
        ) -> None:
            """Registering a plugin makes it fetchable and listed until unregistered."""
            plugin = {"name": "perf", "version": "1.0.0"}
            tm.ok(api.register_plugin("perf", plugin))
            fetched = api.fetch_plugin("perf")
            tm.ok(fetched)
            tm.ok(fetched.value is plugin)
            tm.that(fetched.value, eq=plugin)
            listed = api.list_plugins()
            tm.ok(listed)
            tm.ok("perf" in listed.value)
            tm.ok(api.unregister_plugin("perf"))
            tm.fail(api.fetch_plugin("perf"))

        @staticmethod
        def test_register_plugin_rejects_empty_name(api: FlextDbOracleApi) -> None:
            """register_plugin fails when the plugin name is blank."""
            result = api.register_plugin("", {"x": 1})
            error = tm.fail(result)
            tm.ok("name is required" in error.lower())

        @staticmethod
        def test_fetch_missing_plugin_reports_not_found(
            api: FlextDbOracleApi,
        ) -> None:
            """fetch_plugin fails with a not-found error for an unknown plugin."""
            result = api.fetch_plugin("nonexistent_plugin")
            error = tm.fail(result)
            tm.ok("not found" in error.lower())

        @staticmethod
        def test_unregister_missing_plugin_reports_not_found(
            api: FlextDbOracleApi,
        ) -> None:
            """unregister_plugin fails with a not-found error for an unknown plugin."""
            result = api.unregister_plugin("nonexistent_plugin")
            error = tm.fail(result)
            tm.ok("not found" in error.lower())

        @staticmethod
        def test_instances_have_isolated_plugin_registries() -> None:
            """Plugins registered on one API instance never leak into another."""
            api_a = FlextDbOracleApi(TestsFlextDbOracleApi._settings("a", "A"))
            api_b = FlextDbOracleApi(TestsFlextDbOracleApi._settings("b", "B"))
            api_a.register_plugin("only_a", {"name": "only_a"})
            listed_a = api_a.list_plugins()
            listed_b = api_b.list_plugins()
            tm.ok(listed_a)
            tm.ok(listed_b)
            tm.ok("only_a" in listed_a.value)
            tm.that(listed_b.value, empty=True)

        @staticmethod
        @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
            ("table_name", "columns"),
            [
                ("valid_table", ["col1"]),
                ("VALID_TABLE", ["col1", "col2"]),
                ("table123", ["a", "b", "c"]),
            ],
        )
        def test_build_select_emits_select_over_named_table_and_columns(
            settings: FlextDbOracleSettings,
            table_name: str,
            columns: Sequence[str],
        ) -> None:
            """build_select produces a SELECT that references the table and columns."""
            services = FlextDbOracleApi(settings=settings).oracle_services
            result = services.build_select(table_name, columns)
            tm.ok(result)
            sql_upper = result.value.upper()
            tm.ok("SELECT" in sql_upper)
            tm.ok(table_name.upper() in sql_upper)
            for column_name in columns:
                tm.ok(column_name.lower() in result.value.lower())

        @staticmethod
        def test_build_select_qualifies_with_schema_when_provided(
            settings: FlextDbOracleSettings,
        ) -> None:
            """A schema-qualified build_select references both schema and table."""
            services = FlextDbOracleApi(settings=settings).oracle_services
            result = services.build_select(
                "test_table",
                ["col1"],
                schema_name="test_schema",
            )
            tm.ok(result)
            sql_upper = result.value.upper()
            tm.ok("TEST_SCHEMA" in sql_upper)
            tm.ok("TEST_TABLE" in sql_upper)
