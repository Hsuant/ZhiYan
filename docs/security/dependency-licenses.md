# Direct Dependency License Inventory

Audit date: 2026-12-02.

This inventory covers ZhiYan's direct runtime and development dependencies. It
is an engineering record, not legal advice.

## Method

License values were read from installed package metadata using Python's
`importlib.metadata`. The built wheel metadata was also inspected to confirm
that ZhiYan declares `License-Expression: CC-BY-NC-4.0` and includes
`LICENSE`.

## Direct Dependencies

| Package | Purpose | Declared license |
| --- | --- | --- |
| FastAPI | Runtime API framework | MIT |
| Pydantic | Runtime validation | MIT |
| Pydantic Settings | Runtime configuration | MIT |
| Uvicorn | Runtime ASGI server | BSD-3-Clause |
| SQLAlchemy | Runtime persistence mapping and transactions | MIT |
| Alembic | Runtime migration tooling | MIT |
| psycopg | PostgreSQL driver | LGPL-3.0-only |
| psycopg-binary | PostgreSQL binary driver package | LGPL-3.0-only |
| Mako | Alembic template dependency | MIT |
| Lucide | Vendored icon path data in the Web shell | ISC |
| HTTPX | Test client transport | BSD-3-Clause |
| pytest | Tests | MIT |
| mypy | Static type checking | MIT |
| Ruff | Formatting and linting | MIT |

`psycopg` and `psycopg-binary` declare LGPL-3.0-only. They are used as separate
installed libraries rather than copied into ZhiYan source. Distribution must
preserve their license notices and provide the rights required by LGPL terms.

Lucide icon path data is embedded in the HTML rather than installed as a runtime
package. Its copyright and ISC notice are preserved in
[THIRD_PARTY_NOTICES.md](../../THIRD_PARTY_NOTICES.md) and included as package
license metadata.

## Compatibility Boundary

- The direct dependencies retain their own licenses; ZhiYan's CC BY-NC 4.0
  license does not replace or relicense them.
- MIT and BSD-3-Clause dependencies can be used with a noncommercial project
  when their required copyright and license notices are preserved.
- Runtime dependencies are currently installed separately and are not bundled
  inside the ZhiYan wheel.

## Before Distribution

Complete these steps before publishing a bundle, container image, installer, or
hosted distribution:

1. Generate a complete transitive dependency inventory.
2. Capture LICENSE and NOTICE files from every distributed component.
3. Include required notices in the distribution.
4. Run a dependency vulnerability and license scanner.
5. Review build-only dependencies separately from runtime dependencies.
6. Obtain legal review for the CC BY-NC 4.0 terms and any commercial model.

## Current Limitations

- Transitive dependencies have not yet received a complete license inventory.
- No software bill of materials is generated.
- No automated license-policy gate is configured.
- The project's `LICENSE` text is a modified summary and contains inconsistent
  copyright and attribution names. See
  [assumptions and open questions](../product/assumptions-and-open-questions.md).
