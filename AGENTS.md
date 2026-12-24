# AGENTS.md — flext-db-oracle

Law: `~/.agents/rules/law.md`. Workspace contract: the branch-matched
[FLEXT root](https://github.com/flext-sh/flext/blob/0.12.0-dev/AGENTS.md)
(`../AGENTS.md` inside the workspace). This file holds only this package's facts.

**Package:** `flext_db_oracle` · deps: `flext-cli`, `flext-core`

## Overview

Enterprise Oracle database operations library. Base for the Oracle Singer connectors
(`flext-tap-oracle`, `flext-target-oracle`, `flext-dbt-oracle`).

## Structure

```text
src/flext_db_oracle/
├── api.py            # FlextDbOracleApi facade
├── base.py client.py dispatcher.py exceptions.py
├── services/         # connection, query, schema, SQL building, Singer, plugins, API runtime
├── constants.py typings.py protocols.py models.py utilities.py   # AUTO-GENERATED facets
└── _models/ _utilities/db_oracle.py
```

## Code Map

| Symbol                      | Kind  | Location            | Role                                        |
| --------------------------- | ----- | ------------------- | ------------------------------------------- |
| `FlextDbOracleApi`          | class | `api.py`            | facade; ctor resolves `settings.DbOracle.*` |
| `FlextDbOracleClient`       | class | `client.py`         | connection client                           |
| `FlextDbOracleDispatcher`   | class | `dispatcher.py`     | command dispatch                            |
| `FlextDbOracleServiceQuery` | class | `services/query.py` | query service                               |

## Conventions (specific to this package)

- **Settings are namespaced** — access `settings.DbOracle.*`
  (host/port/user/service_name/context_name), never flat `settings.host`. The API ctor
  resolves them from that namespace.
- Config/settings canonical pattern: ADR-005 (SSOT) and ADR-024 (DI config contract).
- Codemod governance (ast-grep + make mod): ADR-014.

## Anti-Patterns / Gotchas

- Downstream consumers construct config as nested `{"DbOracle": {...}}` — flat
  construction is dropped (`extra=ignore`).

## Commands

Run from the workspace root (selector-free; the root dispatcher routes to every
member — `PROJECT=` is not a root Make variable):

```bash
make check
make tests
```
