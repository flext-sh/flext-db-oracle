"""Behavioral tests for FlextDbOracleExceptions public contract.

Exercises the observable contract of the Oracle exception family: message
propagation, Oracle-specific metadata fields, flext-core inheritance, and
raise/catch semantics. No live Oracle container is required — the exception
classes are pure value types whose contract is fully observable in-process.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from collections.abc import Callable

import flext_infra
from flext_core import FlextExceptions

from flext_db_oracle import FlextDbOracleExceptions
from tests import e, tm


class TestsFlextDbOracleOracleExceptions:
    """Behavioral contract for the Oracle exception family."""

    @staticmethod
    def test_family_alias_exposes_facade() -> None:
        """The `e` alias exported by the module is the facade class itself."""
        tm.ok(e is FlextDbOracleExceptions)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "factory",
        [
            lambda: FlextDbOracleExceptions.Error("boom"),
            lambda: FlextDbOracleExceptions.OracleConnectionError("boom"),
            lambda: FlextDbOracleExceptions.ProcessingError("boom"),
            lambda: FlextDbOracleExceptions.OracleTimeoutError("boom"),
        ],
        ids=["error", "connection", "processing", "timeout"],
    )
    def test_message_is_preserved_and_rendered(
        factory: Callable[[], FlextDbOracleExceptions.Error],
    ) -> None:
        """Every family member preserves its message on the public surface."""
        exc = factory()

        tm.that(exc.message, eq="boom")
        tm.that(str(exc), has="boom")

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("factory", "expected_base"),
        [
            (lambda: FlextDbOracleExceptions.Error("m"), FlextExceptions.BaseError),
            (
                lambda: FlextDbOracleExceptions.OracleConnectionError("m"),
                FlextExceptions.FlextConnectionError,
            ),
            (
                lambda: FlextDbOracleExceptions.ProcessingError("m"),
                FlextExceptions.OperationError,
            ),
            (
                lambda: FlextDbOracleExceptions.OracleTimeoutError("m"),
                FlextExceptions.FlextTimeoutError,
            ),
        ],
        ids=["error", "connection", "processing", "timeout"],
    )
    def test_members_inherit_flext_core_categories(
        factory: Callable[[], BaseException],
        expected_base: type[BaseException],
    ) -> None:
        """Each Oracle error is-a its flext-core category and an e.BaseError."""
        exc = factory()

        tm.that(exc, is_=expected_base)
        tm.that(exc, is_=FlextExceptions.BaseError)
        tm.that(exc, is_=Exception)

    @staticmethod
    def test_error_carries_oracle_metadata() -> None:
        """Error exposes Oracle error code and SQL state as public fields."""
        exc = FlextDbOracleExceptions.Error(
            "table missing",
            oracle_error_code="ORA-00942",
            sql_state="42S02",
        )

        tm.that(exc.oracle_error_code, eq="ORA-00942")
        tm.that(exc.sql_state, eq="42S02")

    @staticmethod
    def test_connection_error_carries_tns_metadata() -> None:
        """OracleConnectionError exposes TNS and connection-string context."""
        exc = FlextDbOracleExceptions.OracleConnectionError(
            "cannot connect",
            tns_error="TNS-12154",
            connection_string="host:1521/XEPDB1",
        )

        tm.that(exc.tns_error, eq="TNS-12154")
        tm.that(exc.connection_string, eq="host:1521/XEPDB1")

    @staticmethod
    def test_processing_error_carries_operation_metadata() -> None:
        """ProcessingError exposes operation type and processing stage."""
        exc = FlextDbOracleExceptions.ProcessingError(
            "insert failed",
            operation_type="INSERT",
            processing_stage="parse",
        )

        tm.that(exc.operation_type, eq="INSERT")
        tm.that(exc.processing_stage, eq="parse")

    @staticmethod
    def test_timeout_error_carries_query_metadata() -> None:
        """OracleTimeoutError exposes query id and elapsed time."""
        exc = FlextDbOracleExceptions.OracleTimeoutError(
            "query timed out",
            query_id="q-42",
            elapsed_time=1.5,
        )

        tm.that(exc.query_id, eq="q-42")
        tm.that(exc.elapsed_time, eq=flext_infra.FlextInfraTestRunner.nodes.approx(1.5))

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "factory",
        [
            lambda: FlextDbOracleExceptions.Error("m"),
            lambda: FlextDbOracleExceptions.OracleConnectionError("m"),
            lambda: FlextDbOracleExceptions.ProcessingError("m"),
            lambda: FlextDbOracleExceptions.OracleTimeoutError("m"),
        ],
        ids=["error", "connection", "processing", "timeout"],
    )
    def test_metadata_defaults_to_none_when_omitted(
        factory: Callable[[], BaseException],
    ) -> None:
        """Optional metadata is absent (None) unless explicitly supplied."""
        exc = factory()

        optional_fields = (
            "oracle_error_code",
            "sql_state",
            "tns_error",
            "connection_string",
            "operation_type",
            "processing_stage",
            "query_id",
            "elapsed_time",
        )
        present = {
            name: getattr(exc, name) for name in optional_fields if hasattr(exc, name)
        }
        tm.ok(all(value is None for value in present.values()))

    @staticmethod
    def test_connection_error_is_raisable_and_catchable_as_category() -> None:
        """A raised OracleConnectionError is caught via its flext-core category."""
        exc = FlextDbOracleExceptions.OracleConnectionError(
            "unreachable",
            tns_error="TNS-12541",
        )

        def _raise() -> None:
            raise exc

        with flext_infra.FlextInfraTestRunner.nodes.raises(
            FlextExceptions.FlextConnectionError
        ) as caught:
            _raise()

        tm.ok(caught.value is exc)
        tm.that(exc.tns_error, eq="TNS-12541")
        tm.that(str(caught.value), has="unreachable")

    @staticmethod
    def test_raise_from_preserves_cause_chain() -> None:
        """Wrapping a driver error preserves the original via __cause__."""
        root = ValueError("ORA-01017: invalid username/password")

        def _translate() -> None:
            try:
                raise root
            except ValueError as driver_error:
                wrapped = FlextDbOracleExceptions.Error(
                    "authentication failed",
                    oracle_error_code="ORA-01017",
                )
                raise wrapped from driver_error

        with flext_infra.FlextInfraTestRunner.nodes.raises(
            FlextDbOracleExceptions.Error
        ) as caught:
            _translate()

        tm.ok(caught.value.__cause__ is root)
        tm.that(caught.value.oracle_error_code, eq="ORA-01017")
