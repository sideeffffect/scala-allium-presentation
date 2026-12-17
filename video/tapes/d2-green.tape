Type `sed -i 's/= Nil/= List(stock.WarehouseSuite(), stock.InvariantSuite())/' ObligationGateSuite.test.scala`
Enter
Sleep 1s
Type "grep -n 'def suites' ObligationGateSuite.test.scala"
Enter
Sleep 3s
Type "mkdir -p specs/plan && cat > specs/plan/out-of-scope.json <<'JSON'"
Enter
Type `[{ "spec": "001-stock", "obligation": "entity-fields.Product",`
Enter
Type `   "reason": "the Scala case class has the fields by construction" }]`
Enter
Type "JSON"
Enter
Sleep 1s
Type "t"
Enter
Sleep 2s
Hide
Wait@5m /^\$ *$/
Show
Sleep 6s
Type `git add -A && git commit -qm "green"`
Enter
Sleep 2s
