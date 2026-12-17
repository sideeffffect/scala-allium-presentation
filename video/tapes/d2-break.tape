Type `sed -i '/obligation("rule-failure.Ship.2")/,/^  }/d' WarehouseSuite.test.scala`
Enter
Sleep 1s
Type "t"
Enter
Sleep 2s
Hide
Wait@5m /^\$ *$/
Show
Sleep 9s
Type "git checkout WarehouseSuite.test.scala"
Enter
Sleep 2s
