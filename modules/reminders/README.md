# 외부 스킬을 켜 두는 알림 훅

[외부 스킬](../../external-skills.md) 두 개는 규칙 문서에 「언제 연다」를 적어 두어도 자주 잊혔다.
그래서 정해진 순간에 지시를 컨텍스트에 넣는 훅을 함께 둔다. 이 훅은 아무것도 막지 않고, 실제로 스킬을 여는 것은 여전히 에이전트의 판단이다.
두 스킬을 설치하지 않았다면 이 훅도 연결하지 않는다.

| 훅 | 언제 | 넣는 지시 |
|---|---|---|
| [task-observer-session-start.sh](hooks/task-observer-session-start.sh) | 세션 시작 | task-observer 를 첫 도구 호출 전에 켜고, 쌓인 관찰 수와 마지막 검토 날짜를 알린다 |
| [humanize-korean-reminder.py](hooks/humanize-korean-reminder.py) | 한국어 문서를 쓰거나 고친 뒤 | 다 쓰고 나면 humanize-korean 으로 한 번 윤문한다. 세션마다 파일 하나에 한 번만 알린다 |

humanize 알림은 `CLAUDE.md`·`SKILL.md` 같은 에이전트 지시문과 `~/.claude/` 아래 내부 기록, 한글이 20자 미만인 파일에는 알리지 않는다.

연결 방법은 [설치 안내](../../docs/setup.md#알림-훅--선택-사항)에 있다.
