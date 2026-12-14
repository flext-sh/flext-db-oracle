"""Behavioral tests for FlextDbOracle Oracle-specific utilities.

These tests assert the OBSERVABLE PUBLIC CONTRACT of ``u.DbOracle.*`` helpers:
returned values, ``r[T]`` success/failure outcomes, error diagnostics, and the
invariants each helper promises (determinism, order-independence, truncation,
whitespace normalization). No private attributes, internal collaborators, or
implementation structures are exercised.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

import flext_infra

from tests import FlextDbOracleSettings, c, t, tm, u


@flext_infra.FlextInfraTestRunner.nodes.mark.unit
class TestsFlextDbOracleUtilitiesUnit:
    """Behavioral contract for u.DbOracle Oracle helper utilities."""

    # Resolved generics, not bare PEP 695 aliases: the adapter form must be a
    # checker-visible type expression (aliases unwrap to the same adapter).
    # Concrete generics only: bare PEP 695 aliases in a runtime union collapse
    # to UnionType/TypeAliasType objects, which the adapter form rejects.
    _JSON_RESULT_ADAPTER: t.TypeAdapter[
        Sequence[Mapping[str, int | str | bool]]
        | Sequence[Mapping[str, str]]
        | Sequence[Mapping[str, int]]
        | None
    ] = u.type_adapter(
        Sequence[Mapping[str, int | str | bool]]
        | Sequence[Mapping[str, str]]
        | Sequence[Mapping[str, int]]
        | None,
    )

    # ------------------------------------------------------------------ #
    # generate_query_hash                                                #
    # ------------------------------------------------------------------ #

    @staticmethod
    def test_generate_query_hash_returns_16_char_alphanumeric() -> None:
        """A hash is a 16-character alphanumeric (hex) string."""
        params: t.IntMapping = {"id": 1}
        hash_value: str = tm.ok(
            u.DbOracle.generate_query_hash(
                "SELECT * FROM table WHERE id = :id",
                params,
            ),
        )
        tm.that(hash_value, is_=str)
        tm.that(len(hash_value), eq=16)
        tm.ok(hash_value.isalnum())

    @staticmethod
    def test_generate_query_hash_is_deterministic_for_same_inputs() -> None:
        """Identical query and params always produce the identical hash."""
        query = "SELECT id, name FROM users WHERE active = :active"
        params: t.IntMapping = {"active": 1}
        first: str = tm.ok(u.DbOracle.generate_query_hash(query, params))
        second: str = tm.ok(u.DbOracle.generate_query_hash(query, params))
        tm.that(first, eq=second)

    @staticmethod
    def test_generate_query_hash_differs_by_params() -> None:
        """Same query with different parameter values yields different hashes."""
        h1: str = tm.ok(u.DbOracle.generate_query_hash("SELECT * FROM t", {"id": 1}))
        h2: str = tm.ok(u.DbOracle.generate_query_hash("SELECT * FROM t", {"id": 2}))
        tm.that(h1, ne=h2)

    @staticmethod
    def test_generate_query_hash_is_case_sensitive_on_query() -> None:
        """The query text is hashed verbatim, so case changes change the hash."""
        h1: str = tm.ok(
            u.DbOracle.generate_query_hash("select * from users where id = :id", {}),
        )
        h2: str = tm.ok(
            u.DbOracle.generate_query_hash("SELECT * FROM USERS WHERE ID = :ID", {}),
        )
        tm.that(h1, ne=h2)

    @staticmethod
    def test_generate_query_hash_is_parameter_order_independent() -> None:
        """Parameter insertion order does not affect the hash (params are sorted)."""
        params1: t.JsonMapping = {"id": 1, "name": "test", "active": True}
        params2: t.JsonMapping = {"name": "test", "active": True, "id": 1}
        query = (
            "SELECT * FROM users WHERE id = :id AND name = :name AND active = :active"
        )
        tm.that(
            tm.ok(u.DbOracle.generate_query_hash(query, params1)),
            eq=tm.ok(u.DbOracle.generate_query_hash(query, params2)),
        )

    @staticmethod
    def test_generate_query_hash_accepts_none_params() -> None:
        """None params are treated as empty and still produce a valid hash."""
        with_none: str = tm.ok(
            u.DbOracle.generate_query_hash("SELECT 1 FROM DUAL", None),
        )
        with_empty: str = tm.ok(
            u.DbOracle.generate_query_hash("SELECT 1 FROM DUAL", {}),
        )
        tm.that(len(with_none), eq=16)
        tm.that(with_none, eq=with_empty)

    @staticmethod
    def test_generate_query_hash_handles_complex_multiline_query() -> None:
        """A complex multi-line Oracle query still hashes to a 16-char string."""
        complex_query = (
            "\n        SELECT u.id, u.name, COUNT(o.id) as order_count\n"
            "        FROM users u\n"
            "        LEFT JOIN orders o ON u.id = o.user_id\n"
            "        WHERE u.created_date >= :start_date\n"
            "        GROUP BY u.id, u.name\n"
            "        ORDER BY order_count DESC\n        "
        )
        params: t.JsonMapping = {"start_date": "2023-01-01", "status": "active"}
        h: str = tm.ok(u.DbOracle.generate_query_hash(complex_query, params))
        tm.that(len(h), eq=16)

    # ------------------------------------------------------------------ #
    # format_sql_for_oracle                                              #
    # ------------------------------------------------------------------ #

    @staticmethod
    def test_format_sql_collapses_internal_whitespace() -> None:
        """Single-spaced SQL is returned unchanged."""
        formatted: str = tm.ok(
            u.DbOracle.format_sql_for_oracle("select id, name from users"),
        )
        tm.that(formatted, eq="select id, name from users")

    @staticmethod
    def test_format_sql_removes_newlines_and_double_spaces() -> None:
        """Newlines and runs of whitespace collapse to single spaces."""
        sql = "\nSELECT   id,\n  name\nFROM users\nWHERE active = 1\n"
        formatted: str = tm.ok(u.DbOracle.format_sql_for_oracle(sql))
        tm.ok("\n" not in formatted)
        tm.ok("  " not in formatted)

    @staticmethod
    def test_format_sql_preserves_all_clause_keywords() -> None:
        """Whitespace normalization preserves every SQL clause keyword."""
        sql = (
            "select distinct u.id, u.email, count(o.id) as order_count "
            "from users u inner join orders o on u.id = o.user_id "
            "where u.created_at >= '2023-01-01' "
            "group by u.id, u.email having count(o.id) > 0 "
            "order by order_count desc, u.email asc"
        )
        formatted: str = tm.ok(u.DbOracle.format_sql_for_oracle(sql)).upper()
        tm.that(
            formatted,
            has=[
                "SELECT",
                "FROM",
                "INNER",
                "JOIN",
                "WHERE",
                "GROUP",
                "BY",
                "HAVING",
                "ORDER",
            ],
        )

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("raw", "expected"),
        [("", ""), ("   \n\t  ", "")],
        ids=["empty", "whitespace-only"],
    )
    def test_format_sql_empty_or_blank_yields_empty_string(
        raw: str,
        expected: str,
    ) -> None:
        """Empty or whitespace-only input normalizes to an empty string."""
        tm.that(tm.ok(u.DbOracle.format_sql_for_oracle(raw)), eq=expected)

    # ------------------------------------------------------------------ #
    # escape_oracle_identifier                                           #
    # ------------------------------------------------------------------ #

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("identifier", "expected"),
        [("users", "users"), ("userTable", "userTable"), ("user_table", "user_table")],
    )
    def test_escape_identifier_returns_valid_identifier_unchanged(
        identifier: str,
        expected: str,
    ) -> None:
        """Valid alphanumeric/underscore identifiers pass through unchanged."""
        tm.that(tm.ok(u.DbOracle.escape_oracle_identifier(identifier)), eq=expected)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("identifier", "error_substring"),
        [
            ("user's", "Invalid Oracle identifier"),
            ("user$table", "Invalid Oracle identifier"),
            ("user#table", "Invalid Oracle identifier"),
            ("", "Empty Oracle identifier"),
            ("   ", "Empty Oracle identifier"),
            ("user@table", "Invalid Oracle identifier"),
            ("user table", "Invalid Oracle identifier"),
        ],
    )
    def test_escape_identifier_rejects_invalid_input(
        identifier: str,
        error_substring: str,
    ) -> None:
        """Invalid/empty identifiers fail with the matching diagnostic message."""
        tm.fail(u.DbOracle.escape_oracle_identifier(identifier), has=error_substring)

    @staticmethod
    def test_escape_identifier_at_max_length_is_unchanged() -> None:
        """An identifier exactly at the max length is returned in full."""
        max_len = c.DbOracle.MAX_IDENTIFIER_LENGTH
        escaped: str = tm.ok(u.DbOracle.escape_oracle_identifier("a" * max_len))
        tm.that(len(escaped), eq=max_len)

    @staticmethod
    def test_escape_identifier_over_max_length_is_truncated() -> None:
        """An over-length identifier is truncated to exactly the max length."""
        max_len = c.DbOracle.MAX_IDENTIFIER_LENGTH
        escaped: str = tm.ok(u.DbOracle.escape_oracle_identifier("a" * (max_len + 25)))
        tm.that(len(escaped), eq=max_len)

    # ------------------------------------------------------------------ #
    # validate_identifier                                                #
    # ------------------------------------------------------------------ #

    @staticmethod
    def test_validate_identifier_accepts_valid_name() -> None:
        """A valid identifier validates successfully returning True."""
        tm.ok(tm.ok(u.DbOracle.validate_identifier("VALID_TABLE")))

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("identifier", "error_substring"),
        [
            ("", "Empty"),
            ("A" * (c.DbOracle.MAX_IDENTIFIER_LENGTH + 1), "too long"),
            ("SELECT", "reserved"),
        ],
        ids=["empty", "too-long", "reserved-word"],
    )
    def test_validate_identifier_rejects_invalid_name(
        identifier: str,
        error_substring: str,
    ) -> None:
        """Empty, over-length, and reserved names fail with matching diagnostics."""
        tm.fail(u.DbOracle.validate_identifier(identifier), has=error_substring)

    # ------------------------------------------------------------------ #
    # format_query_result                                                #
    # ------------------------------------------------------------------ #

    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "data",
        [
            [{"id": 1, "name": "John", "active": True}],
            [],
            [{"key": "non-serializable-test"}],
            [{"id": 1, "name": "John"}],
            [{"id": 1}],
            ({"id": 1, "name": "John"},),
            (),
        ],
        ids=[
            "full",
            "empty",
            "non-serializable",
            "table",
            "single",
            "tuple",
            "empty-tuple",
        ],
    )
    def test_format_query_result_json_is_reparseable(
        self,
        data: list[t.JsonValue] | tuple[t.JsonValue, ...],
    ) -> None:
        """JSON formatting yields a string that re-parses to the same shape."""
        formatted: str = tm.ok(u.DbOracle.format_query_result(data, "json"))
        tm.that(formatted, is_=str)
        if data:
            parsed = self._JSON_RESULT_ADAPTER.validate_json(formatted)
            tm.that(parsed, none=False)

    @staticmethod
    def test_format_query_result_table_returns_string_repr() -> None:
        """Non-JSON (table) formatting returns the string representation."""
        data: list[t.JsonValue] = [{"id": 1, "name": "John"}]
        formatted: str = tm.ok(u.DbOracle.format_query_result(data, "table"))
        tm.that(formatted, eq=str(data))
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            c.PydanticSerializationError, match="range"
        ):
            u.normalize_to_json_value(range(3))

    @staticmethod
    def test_format_query_result_defaults_to_table() -> None:
        """Omitting the format argument formats as table (string repr)."""
        data: list[t.JsonValue] = [{"id": 7}]
        tm.that(tm.ok(u.DbOracle.format_query_result(data)), eq=str(data))


@flext_infra.FlextInfraTestRunner.nodes.mark.unit
class TestsFlextDbOracleUtilitiesEnvironmentAndSql:
    """Environment loading and composed offline Oracle SQL contracts."""

    @staticmethod
    def test_settings_from_env_reads_public_fields() -> None:
        """Env vars populate the public DbOracle namespace at construction."""
        FlextDbOracleSettings.reset_for_testing()
        with u.Tests.env_vars_context({
            "ORACLE_DBORACLE__HOST": "test-host",
            "ORACLE_DBORACLE__PORT": "1522",
            "ORACLE_DBORACLE__USERNAME": "testuser",
        }):
            settings = FlextDbOracleSettings()
        tm.that(settings, is_=FlextDbOracleSettings)
        tm.that(settings.DbOracle.host, eq="test-host")
        tm.that(settings.DbOracle.port, eq=1522)
        tm.that(settings.DbOracle.username, eq="testuser")

    # ------------------------------------------------------------------ #
    # Offline Oracle SQL utility contracts                               #
    # ------------------------------------------------------------------ #

    @staticmethod
    def test_escape_identifier_builds_safe_ddl() -> None:
        """Escaped identifier can be composed into Oracle DDL text."""
        escaped_name: str = tm.ok(u.DbOracle.escape_oracle_identifier("test_table"))
        ddl = f"CREATE TABLE {escaped_name} (id NUMBER PRIMARY KEY, name VARCHAR2(100))"
        tm.that(ddl, has="CREATE TABLE test_table")
        tm.that(ddl, has="id NUMBER PRIMARY KEY")

    @staticmethod
    def test_query_hash_consistency_for_oracle_sql() -> None:
        """Query hashing stays consistent and value-sensitive for Oracle SQL."""
        sql = "SELECT id, name FROM test_table WHERE active = :active"
        h1: str = tm.ok(u.DbOracle.generate_query_hash(sql, {"active": 1}))
        h2: str = tm.ok(u.DbOracle.generate_query_hash(sql, {"active": 1}))
        h3: str = tm.ok(u.DbOracle.generate_query_hash(sql, {"active": 0}))
        tm.that(h1, eq=h2)
        tm.that(h1, ne=h3)

    @staticmethod
    def test_format_sql_preserves_oracle_clause_keywords() -> None:
        """SQL formatting preserves clause keywords for real Oracle queries."""
        sql = (
            "select id, name, count(*) as cnt from test_table "
            "group by id, name order by cnt desc"
        )
        formatted: str = tm.ok(u.DbOracle.format_sql_for_oracle(sql)).lower()
        tm.that(formatted, has=["select", "from", "group by", "order by"])
