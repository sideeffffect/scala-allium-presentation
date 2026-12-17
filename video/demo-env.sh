# Sourced (hidden) at the start of every tape. build.py substitutes {demo} and {repo}.
cd {demo}
export PATH="$HOME/.cache/allium-cli/3.10.0:$PATH"
export PS1='\[\e[1;32m\]$\[\e[0m\] '
export SNIPPETS={repo}/demos/snippets
plugin="$(ls -d "$HOME"/.claude/plugins/cache/juxt-plugins/allium/* | sort -V | tail -1)"
# Claude Code, headless, with only the Allium plugin (no personal settings), allowed to edit files and run the
# build and the allium CLI
ai() { claude -p "$*" --setting-sources project,local --strict-mcp-config --plugin-dir "$plugin" \
  --permission-mode acceptEdits --allowedTools Read Grep Glob \
  'Bash(scala-cli *)' 'Bash(allium *)' 'Bash(git diff*)' 'Bash(git status*)' 2>/dev/null; }
alias t='scala-cli test . 2>&1 | grep -E "^specs/|^001-stock|==> |finished:"'
