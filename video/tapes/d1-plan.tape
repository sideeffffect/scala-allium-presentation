Type `allium plan specs/001-stock.allium | jq -r '.obligations[] | "\(.id)    \(.expression // "")"'`
Enter
Sleep 8s
Type `git add -A && git commit -qm "spec"`
Enter
Sleep 2s
