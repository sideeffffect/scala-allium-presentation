Type `alias t='scala-cli test . 2>&1 | grep -E "^specs/|^001-stock|==> |finished:"'`
Enter
Sleep 1s
Type "t"
Enter
Sleep 2s
Hide
Wait@5m /^\$ *$/
Show
Sleep 10s
Type `git add -A && git commit -qm "gate"`
Enter
Sleep 2s
