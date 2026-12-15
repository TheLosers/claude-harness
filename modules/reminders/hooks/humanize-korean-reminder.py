#!/usr/bin/env python3
"""Claude Code PostToolUse(Write|Edit) 훅 — 한국어 문서를 쓰면 humanize-korean 으로 마무리하라는 지시를 넣는다.

규칙 문서만으로는 발동이 보장되지 않아서 둔다.
세션마다 파일 하나에 한 번만 알린다. 같은 문서를 여러 번 고쳐도 지시는 한 번 들어간다.

설정: HUMANIZE_REMINDER_STATE (기본 ~/.claude/state/humanize-korean)
"""
import json
import os
import re
import sys

HOME = os.path.expanduser("~")
STATE_DIR = os.environ.get("HUMANIZE_REMINDER_STATE") or os.path.join(HOME, ".claude/state/humanize-korean")
DOC_EXT = (".md", ".markdown", ".txt")
# 사람이 읽을 문서가 아닌 내부 기록은 뺀다.
SKIP_PREFIXES = (
    HOME + "/.claude/",
    "/private/tmp/",
    "/tmp/",
)
SKIP_PARTS = ("/.omc/", "/_workspace/", "/node_modules/", "/.claude/")
# 에이전트에게 주는 지시문은 사람이 읽는 문서가 아니라서 뺀다.
SKIP_NAMES = ("CLAUDE.md", "AGENTS.md", "SKILL.md", "GEMINI.md")
HANGUL = re.compile(r"[가-힣]")
MIN_HANGUL = 20  # 한글이 몇 글자만 섞인 영어 문서는 뺀다


def is_korean_doc(path):
    if not path.lower().endswith(DOC_EXT):
        return False
    if os.path.basename(path) in SKIP_NAMES:
        return False
    if path.startswith(SKIP_PREFIXES) or any(p in path for p in SKIP_PARTS):
        return False
    try:
        with open(path, encoding="utf-8", errors="ignore") as f:
            return len(HANGUL.findall(f.read())) >= MIN_HANGUL
    except OSError:
        return False


def first_time_in_session(session, path):
    try:
        return _record(session, path)
    except OSError as e:
        # 알림 훅이라 상태를 못 남기면 알림만 포기한다. 편집은 막지 않는다.
        print("humanize-korean-reminder: 상태 파일을 쓸 수 없다: %s" % e, file=sys.stderr)
        return False


def _record(session, path):
    os.makedirs(STATE_DIR, exist_ok=True)
    seen_file = os.path.join(STATE_DIR, "seen-%s.txt" % re.sub(r"[^A-Za-z0-9._-]", "_", session))
    seen = set()
    if os.path.exists(seen_file):
        with open(seen_file, encoding="utf-8") as f:
            seen = set(f.read().splitlines())
    if path in seen:
        return False
    with open(seen_file, "a", encoding="utf-8") as f:
        f.write(path + "\n")
    return True


def main():
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        return 0

    if not isinstance(payload, dict):
        return 0
    tool_input = payload.get("tool_input")
    path = tool_input.get("file_path") if isinstance(tool_input, dict) else None
    if not isinstance(path, str):
        return 0
    session = str(payload.get("session_id") or "unknown")
    if not is_korean_doc(path) or not first_time_in_session(session, path):
        return 0

    msg = (
        "한국어 문서를 썼다: %s\n"
        "이 문서를 다 쓰고 나면, 사용자에게 넘기기 전에 humanize-korean 스킬로 한 번 윤문한다"
        "(고칠 때마다 돌리지 말고 마지막에 한 번). "
        "스킬이 만드는 _workspace/ 가 저장소에 남지 않도록 `cd \"%s\"` 한 뒤 그 아래에 만든다. "
        "코드 블록·명령·경로·이슈 번호·코드에 있는 이름은 바꾸지 않는다. "
        "윤문본을 원래 파일에 반영한 뒤, 무엇을 바꿨는지 한 줄로 보고한다."
    ) % (path, STATE_DIR)
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PostToolUse", "additionalContext": msg}}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
