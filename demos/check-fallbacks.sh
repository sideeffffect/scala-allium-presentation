#!/usr/bin/env bash
# CI check: the demo starter and the fallbacks of demos/1-specify.md and demos/2-capture.md still work.
set -euo pipefail
repo="$(cd "$(dirname "$0")/.." && pwd)"
dir="$(mktemp -d)"
trap 'rm -rf "$dir"' EXIT
cp -r "$repo/demos/start/." "$dir"
cd "$dir"

# demo 1 fallback: the reference spec
mkdir -p specs/plan
cp "$repo/examples/01-plan/specs/001-stock.allium" specs/

# demo 2, step 2: the gate alone must be red
cp "$repo/demos/snippets/ObligationGateSuite.test.scala" .
if scala-cli test . > red.log 2>&1; then echo "expected the gate to fail"; exit 1; fi
grep -q 'missing: 7' red.log || { cat red.log; exit 1; }

# demo 2 fallback: the reference tests, registered, with the data files → green
cp "$repo/examples/02-munit-gate/WarehouseSuite.test.scala" .
cp "$repo/examples/02-munit-gate/specs/plan/"*.json specs/plan/
sed -i 's/private def suites: List\[munit.Suite\] = Nil/private def suites: List[munit.Suite] = List(stock.WarehouseSuite())/' \
  ObligationGateSuite.test.scala
scala-cli test . | tee green.log
grep -q 'missing: 0' green.log
echo "demo fallbacks OK"
