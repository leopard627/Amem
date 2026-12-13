# Codex와 Claude Code에서 Amem 활동 확인하기

[English](ACTIVITY.md) · [Amem 소개](../README.ko.md)

저장과 검색이 언제 성공했는지 확인할 수 있는 미리보기입니다. 화면을 새로 그릴 때 Amem API를 호출하지 않습니다. 실제 저장·검색 요청은 사용량에 반영됩니다.

| 설정 | 표시 방식 |
| --- | --- |
| 미설정 | 활동 표시 꺼짐. 상태 파일을 만들지 않습니다. |
| `AMEM_ACTIVITY=messages` | 동작 직후 짧은 문구를 보여줍니다. 도구에 따라 경고처럼 보일 수 있습니다. 상태 파일을 만들지 않습니다. |
| `AMEM_ACTIVITY=statusline` | 현재 세션의 마지막 동작과 시각을 터미널에 표시합니다. 아래 도구별 설정도 필요합니다. |

## 설치

기존 ZIP에는 `amem-activity`가 없습니다. macOS 또는 Linux에서 현재 저장소를 내려받고 저장소 루트에서 실행하세요. `AMEM_CAPTURE_ROOT`는 실제로 접근을 허용한 프로젝트의 절대경로로 바꾸세요.

~~~sh
export AMEM_KIT="$PWD"
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
AMEM_ACTIVITY_LANG=ko python examples/activity.py
export AMEM_ACTIVITY=messages
export AMEM_ACTIVITY_LANG=ko
export AMEM_CAPTURE_ROOT=/absolute/path/to/approved-project
~~~

같은 셸에서 아래 명령으로 도구를 실행하세요. 검색은 [공식 설정 안내](https://alprouter.com/docs/amem-agent-plugins)에 따라 MCP 서버 이름을 `amem`으로 설정합니다. 기존 MCP가 있으면 자동 저장을 켜지 않아도 검색과 조회 결과를 표시할 수 있습니다.

**자동 저장은 선택 사항입니다.** 켜기 전에 아래 [데이터와 권한](#데이터와-권한)을 확인하세요. 신뢰할 수 있는 실행 환경에서 `ALPROUTER_API_KEY`와 `AMEM_USER_ID`를 준비하고 동의한 경우에만 `AMEM_WRITE_CONSENT=1`을 설정하세요. 저장과 검색이 같은 기억을 쓰려면 두 연결의 프로젝트와 사용자가 일치해야 합니다. 자동 저장을 중지하려면 동의 변수를 해제하고 도구를 다시 시작하세요.

## Codex

~~~sh
codex plugin marketplace add leopard627/Amem
codex plugin add amem@alprouter
cd "$AMEM_CAPTURE_ROOT"
codex
~~~

로컬 복사본에서 시험하려면 첫 명령에 `codex plugin marketplace add "$AMEM_KIT"`을 쓰세요. `/hooks`에서 실행 경로를 검토하고 사용할 훅을 승인하세요. `/mcp`에서 조회 도구가 연결됐는지 확인합니다. 이미 `alprouter` 마켓플레이스가 있다면 경로와 플러그인 버전부터 확인하세요. `amem-capture`와 `amem-activity` 모두 이 가상환경의 명령이어야 합니다.

### Codex CLI 하단 표시

선택 기능입니다. 실행 셸에 `AMEM_ACTIVITY=statusline`을 설정하고 Codex 설정에 아래 항목을 추가하세요. 실행 경로를 설치한 가상환경의 절대경로로 바꾸세요.

~~~toml
[mcp_servers.amem_activity]
command = "/absolute/path/to/Amem/.venv/bin/amem-activity"
args = ["codex"]
env = { AMEM_ACTIVITY = "statusline", AMEM_ACTIVITY_LANG = "ko" }
~~~

지원하는 CLI에서 `/experimental`의 Custom status line을 켜고 CLI를 다시 시작하세요. `/statusline`에서 Amem을 선택하면 기존 하단 표시 대신 Amem 배지와 최근 활동이 나옵니다. 원복하려면 이전 상태 표시를 선택하고 위 설정만 삭제하세요. 실험 기능이며 데스크톱 앱에는 훅 알림만 보일 수 있습니다.

## Claude Code

가상환경을 활성화한 셸에서 한 가지 방식만 선택하세요. GitHub에서 설치할 때는 다음 명령을 사용합니다.

~~~sh
claude plugin marketplace add leopard627/Amem
claude plugin install amem@alprouter
cd "$AMEM_CAPTURE_ROOT"
claude
~~~

한 세션에서만 로컬 복사본을 시험할 때는 설치 단계를 생략하고 아래 명령을 쓰세요.

~~~sh
cd "$AMEM_CAPTURE_ROOT"
claude --plugin-dir "$AMEM_KIT/editors/claude-code"
~~~

`/hooks`와 `/mcp`에서 각각 플러그인의 이벤트와 검색 연결을 확인하세요.

### Claude Code 하단 표시

선택 기능입니다. 실행 셸에 `AMEM_ACTIVITY=statusline`을 설정하세요. 기존 하단 표시가 없다면 Claude Code 설정에 아래 항목을 추가하세요. 실행 환경의 PATH가 다르면 가상환경의 명령을 절대경로로 지정하세요.

~~~json
{
  "statusLine": { "type": "command", "command": "amem-activity claude" }
}
~~~

기존 표시가 있다면 설정을 유지하세요. 기존 스크립트에서 같은 상태 JSON을 `amem-activity claude`에도 전달하고 출력된 한 줄을 원하는 위치에 덧붙이면 됩니다. 표시 시점은 Claude Code의 갱신 주기에 따릅니다.

## 문구 해석

- `로컬`은 저장 API가 이 컴퓨터의 루프백 주소로 설정된 경우에만 나옵니다. 원격 연결은 `AlpRouter` 또는 `별도 서버`로 표시합니다.
- `MCP · 검색 3건`은 반환된 검색 결과가 3개라는 뜻입니다. 답변에 인용된 건수나 토큰 절감량을 의미하지 않습니다. MCP 연결 대상은 자동 저장 대상과 다를 수 있습니다.
- 새로 저장했으면 `저장됨`, 새 기록이 없으면 `기존 기록 유지`, 필터를 통과하지 못하면 `저장 제외`가 나옵니다. 통신 오류나 불명확한 응답은 `미확인`으로 남습니다.
- 하단 표시에는 도구와 세션이 일치하는 최근 15분 내 마지막 동작만 나옵니다. 세션 식별자가 다르거나 해당 훅을 실행하지 않는 환경에서는 표시되지 않을 수 있습니다.

## 데이터와 권한

기본 API는 AlpRouter의 호스팅 서비스입니다. 자동 저장은 `AMEM_BASE_URL`, stdio MCP 서버는 `ALPROUTER_BASE_URL`을 따릅니다. 두 설정은 독립적입니다. 로컬에서 플러그인을 실행해도 메시지가 외부 서버로 전송될 수 있습니다.

자동 저장을 켜면 승인한 프로젝트의 질문과 최종 답변, 이벤트 정보가 설정한 서버로 전송됩니다. 세션과 이벤트 식별자는 해시 처리합니다. 일부 인증 정보 패턴과 긴 메시지는 건너뛰지만 모든 비밀을 걸러낼 수는 없습니다.

상태 표시 기능은 일치하는 MCP 결과에서 건수와 저장 여부만 읽습니다. 하단 표시 모드에서는 `~/.amem-activity`에 도구·세션별로 상태 파일 하나를 갱신합니다. 파일명은 해시이며 시각·작업·결과·대상 구분만 담습니다. 표시가 만료돼도 파일은 남습니다. `amem-activity clear`로 모든 세션의 로컬 표시 기록을 지울 수 있습니다. 서버에 저장한 기억은 유지됩니다.

기존 ZIP에서는 자동 저장 동의 변수를 stdio MCP 쓰기 도구에도 썼습니다. 이번 버전은 `AMEM_MCP_WRITE_CONSENT=1`을 별도로 설정해야 직접 저장과 삭제 미리보기 도구가 열립니다. 읽기 전용으로 쓸 때는 이 변수를 설정하지 마세요.

[Codex 훅](https://learn.chatgpt.com/docs/hooks) · [Claude Code 훅](https://code.claude.com/docs/en/hooks) · [Claude Code 상태 표시](https://code.claude.com/docs/en/statusline)
