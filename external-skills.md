# 함께 참고하는 외부 스킬

아래 자료는 이 저장소의 자체 구현이 아니다. 원문을 복제하거나 자동 설치하지 않고 출처만 연결한다.
사용하려면 각 저장소의 설치 방법과 라이선스를 먼저 확인한다.

- [task-observer — one-skill-to-rule-them-all](https://github.com/rebelytics/one-skill-to-rule-them-all)
- [karpathy-guidelines의 배경이 된 원문](https://x.com/karpathy/status/2015883857489522876)
- [humanize-korean — im-not-ai](https://github.com/epoko77-ai/im-not-ai): AI 가 쓴 한국어 글의 티를 찾아 고치는 스킬. 밖에 올리는 한국어 문서를 다 쓴 뒤 한 번 돌린다

task-observer 와 humanize-korean 은 정해진 순간에 지시를 넣는 [알림 훅](modules/reminders/README.md)을 함께 쓴다.
자주 쓰지 않는 스킬은 설치해 두되 `disable-model-invocation: true` 로 자동 호출을 끈다. 그러면 스킬 목록이 짧아지고, 필요할 때 `/이름` 으로 부른다.

외부 스킬의 관찰 기록과 작업 메모는 공개판에 포함하지 않는다.
