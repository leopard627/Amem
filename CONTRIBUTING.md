# Contributing to Amem

[English guide](README.md) · [한국어 안내](README.ko.md)

Small pull requests are welcome. Good first changes include a failing test with synthetic events, a clearer setup step, an editor adapter, or a translation. Explain what failed, which host and version you used, and what a user should see.

## Run offline checks

Run these commands from the repository root. Use a current Python and Node.js installation. The tests use synthetic data and require no service credentials.

~~~sh
python3 -m unittest discover -s tests
npm test
~~~

To test the installed commands, use the virtual environment from the [quickstart](README.md#try-the-activity-display-offline). Run `python examples/activity.py` with `AMEM_ACTIVITY_LANG=en` and `AMEM_ACTIVITY_LANG=ko`. When changing plugin manifests, also test a clean installation in an isolated profile.

## Review checklist

- Keep message capture off until a participant opts into the specific workspace.
- Cover empty responses, timeouts and repeated events. Check that a failed hook lets the session continue.
- Keep user-facing instructions in English and Korean in sync.
- Use sample data. Never post credentials, tool output, customer conversations, local configuration, or identifiers in issues or fixtures.
- Report sensitive problems privately through [AlpRouter](https://alprouter.com/) using the business contact option. Mention the affected release and a safe reproduction. Leave out live keys.

## 한국어

재현 가능한 예제, 테스트, 편집기 연동과 번역 개선을 환영합니다. 위 명령으로 테스트한 뒤 사용한 도구와 버전, 기대한 동작, 실제 결과를 설명해 주세요. 테스트에는 가상 데이터만 사용하세요. 설정과 사용법이 바뀌면 한국어와 영어 문서를 함께 수정하세요.

보안 문제는 공개 이슈에 올리지 말고 [AlpRouter](https://alprouter.com/) 하단의 비즈니스 문의로 알려 주세요. 키와 실제 고객 대화는 첨부하지 마세요.
