#!/bin/sh
# task-observer-session-start.sh — Claude Code SessionStart 훅
#
# task-observer 스킬을 켜라는 지시와 관찰 기록 상태를 세션 컨텍스트에 넣는다.
# 스킬 설명만으로는 발동이 보장되지 않아서 둔다. 훅은 지시를 넣을 뿐이고, 스킬을 여는 것은 여전히 에이전트다.
#
# 설정: TASK_OBSERVER_DIR (기본 ~/.claude/skill-observations)
# 필요한 것: python3 (JSON 출력용)

d="${TASK_OBSERVER_DIR:-$HOME/.claude/skill-observations}"
count=$(ls "$d/observation-log"/*.md 2>/dev/null | wc -l | tr -d ' ')
last=$(cat "$d/last-review-date.txt" 2>/dev/null || echo never)

# 지시문은 원저자 문구를 그대로 쓴다: https://github.com/rebelytics/one-skill-to-rule-them-all
msg="Before the first tool call of this session - and before writing or proposing a plan, not merely before executing one - invoke the task-observer skill AND execute its Session Start Protocol (storage check, frontmatter scan, review trigger). Loading the skill and running the protocol are separate steps. Any turn that will involve a tool call counts; do not classify the session as too simple from its opening message. Observation log lives at $d/observation-log/."

if [ "$count" -gt 0 ]; then
  msg="$msg Currently $count observation file(s); last review: $last."
  [ "$last" = "never" ] && msg="$msg No review has ever run - offer one."
else
  msg="$msg The observation log is currently empty."
fi

printf '%s' "$msg" | python3 -c '
import json, sys
print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": sys.stdin.read()}}))
'
