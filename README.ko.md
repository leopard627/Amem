<p align="center"><a href="https://alprouter.com/addons/amem"><img src="docs/amem.webp" width="226" alt="Amem"></a></p>

<h1 align="center">Amem 에이멤</h1>
<p align="center">AI 서비스와 코딩 에이전트를 위한 장기 기억</p>
<p align="center"><a href="README.md">English</a> · <a href="#벤치마크">벤치마크</a> · <a href="https://alprouter.com/addons/amem">제품 소개</a> · <a href="https://alprouter.com/docs/amem">개발자 문서</a> · <a href="docs/ACTIVITY.ko.md">Codex와 Claude Code 설정</a></p>

지난주에 팀이 패키지 관리자를 pnpm으로 정했습니다. 오늘은 다른 코딩 도구에서 새 세션을 열었습니다. Amem에 결정을 저장해 두면 에이전트가 이전 대화 전체를 읽지 않고도 결정과 출처를 찾을 수 있습니다.

여기는 [AlpRouter의 Amem](https://alprouter.com/addons/amem) 공식 클라이언트 저장소입니다. Python·JavaScript SDK, Amem API에 연결하는 MCP 서버, 편집기 플러그인을 제공합니다. 기억을 저장하고 검색하는 서비스는 별도로 운영하며, 기존에 쓰던 모델과 함께 사용할 수 있습니다.

## 벤치마크

2026년 12월 12~13일, AlpRouter가 공개 영어 대화로 Amem을 연동한 AI 비서를 평가했습니다. 최종 답변은 LLM이 채점했습니다.

<p align="center">
  <a href="https://alprouter.com/blog/amem-ai-memory-benchmarks#results"><img src="docs/benchmarks-accuracy.ko.svg" width="368" alt="최종 답변 정답률은 LoCoMo 유형 1~4에서 96.88%, LongMemEval-S에서 95.4%였습니다."></a>
  <a href="https://alprouter.com/blog/amem-ai-memory-benchmarks#results"><img src="docs/benchmarks-beam.ko.svg" width="368" alt="부분점수를 포함한 평균은 100점 만점에 BEAM 1M 76.96점, BEAM 10M 67.42점이었습니다."></a>
</p>

<details>
<summary>문항 수와 채점 방식, 결과 해석 시 유의점</summary>

| 벤치마크 | 결과 | 문항 수 |
| --- | ---: | --- |
| LoCoMo 유형 1~4 | **96.88%** | 1,540문항 중 1,492개 정답 |
| LongMemEval-S | **95.4%** | 500문항 중 477개 정답 |
| BEAM 1M | **76.96/100** | 700문항 중 365개 만점 |
| BEAM 10M | **67.42/100** | 200문항 중 92개 만점 |

- 12월 12일에 별도로 평가한 **LongMemEval-S** 500문항에는 근거가 부족한 질문 30개도 포함했습니다. AI 비서는 이 중 28개에서 답변을 올바르게 보류했습니다.
- 12월 13일에는 위 표의 **LoCoMo와 BEAM** 2,440문항을 모두 채점했습니다. BEAM은 평가 항목마다 0점, 0.5점 또는 1점을 주고 문항별 평균을 구한 뒤 모든 문항에 같은 가중치를 적용했습니다.
- 이번 공개 데이터는 개발 과정에서도 사용했습니다. LoCoMo와 BEAM은 요약 기능을 개선 중인 개발 버전으로 평가했습니다. 한국어 환경이나 다른 모델, 실제 업무에서는 결과가 달라질 수 있습니다.

</details>

[전체 평가 보고서](https://alprouter.com/blog/amem-ai-memory-benchmarks#results) · [LongMemEval-S 유형별 결과](https://alprouter.com/blog/amem-longmemeval-s-95-4#results)

### Amem·Mem0·Hindsight의 공개 벤치마크 4종 비교

2026년 12월 13일 기준 각 팀이 영어로 따로 평가한 결과입니다. 답변 모델과 문맥 길이, 채점 조건에 차이가 있습니다. 첫 두 행은 최종 답변 정답률이고, BEAM 두 행은 부분점수를 포함한 100점 만점 평균입니다.

| 벤치마크 | Amem | Mem0 | Hindsight |
| --- | ---: | ---: | ---: |
| LoCoMo (1–4) | 96.88% | 92.5% | 92.0% |
| LongMemEval-S | 95.4% | 94.8% | 94.6% |
| BEAM 1M | 76.96 | 64.1 | 73.9 |
| BEAM 10M | 67.42 | 48.6 | 64.1 |

LongMemEval-S 500문항에서 정답 수는 차례로 **477개, 474개, 473개**였습니다. 여러 대화의 정보를 합치는 유형에서는 Amem과 Mem0가 각각 133문항 중 124개를 맞혔습니다. BEAM 10M의 선호 반영 20문항에서는 Mem0가 90.4점, Amem이 72.50점을 받았습니다.

[Mem0 Platform v3의 두 설정](https://github.com/mem0ai/memory-benchmarks/blob/4b61c5d31b9c668a12b4f5e78064248a02c82d2b/README.md#results) 중 각 행에서 더 높은 값을 썼습니다. LongMemEval-S는 Top 50에서 94.8%, Top 200에서 94.4%였습니다. 나머지 세 행은 Top 200입니다. Hindsight는 [공식 평가표](https://benchmarks.hindsight.ai/benchmarks)와 [실행별 기록](https://github.com/hindsightai/agent-memory-benchmark/blob/d0c47a0b5d84e06ffe4df0ebba1bee13d04c04b1/results-manifest.json)을 대조했습니다. Amem의 일부 평가는 개발 중인 기능을 포함합니다. 비용과 속도를 비교하려면 같은 업무에서 목표 정확도를 맞춰 측정해야 합니다.

<details>
<summary>Amem 개발판에서 문맥 구성 시간과 재정렬 입력량은 얼마나 바뀌었나요?</summary>

2026년 12월 13일, BEAM 900문항의 검색 후보와 순서를 고정했습니다. 기존판과 개선판을 각각 두 번씩 측정하고 두 번째에는 실행 순서를 바꿨습니다. 인용문과 모델에 전달할 문맥은 모든 문항에서 일치했습니다. 아래 시간은 처음 문맥을 구성하는 단계에만 해당합니다.

| 평가 | 문항 수 | 기존 평균 | 개선판 평균 |
| --- | ---: | ---: | ---: |
| BEAM 1M | 700 | 33.66ms | 28.95ms |
| BEAM 10M | 200 | 36.71ms | 32.01ms |

별도 실험에서는 가상의 한국어 예약 기록 32건에 대해 자동 생성한 식별자를 덜어내자 선택형 재정렬 입력이 2,414토큰에서 1,103토큰으로 줄었습니다. 사용자가 이름을 지정한 경우에는 1,295토큰으로 같았습니다. o200k_base로 질문과 후보 JSON만 세고 지시문과 출력은 제외했습니다. 재정렬 품질, 최종 정답률, 전체 응답 시간과 실제 청구액 변화는 이번에 측정하지 않았습니다.

</details>

## 키 없이 먼저 체험하기

아래 예제는 가상 이벤트로 두 플러그인의 표시 문구를 확인합니다. 대화를 저장하거나 API를 호출하지 않습니다.

~~~sh
git clone https://github.com/leopard627/Amem.git
cd Amem
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
AMEM_ACTIVITY_LANG=ko python examples/activity.py
~~~

~~~text
Amem · 로컬 · 질문 저장됨
Amem · MCP · 검색 3건
Amem · AlpRouter · 답변 기존 기록 유지
Amem · AlpRouter · 답변 저장 미확인
~~~

서버가 새 기록을 확인했을 때만 저장됐다고 표시합니다. 응답이 늦거나 끊어지면 미확인으로 남습니다. 검색 건수는 서버가 반환한 기록 수입니다. 모델이 최종 답변에 몇 건을 반영했는지는 이 숫자로 알 수 없습니다.

[Codex와 Claude Code에서 표시 켜기](docs/ACTIVITY.ko.md)

## Amem Weave(위브)

PL-17을 제안한 뒤 일정을 변경하고 나중에 철회했다면 [Amem Weave](https://alprouter.com/docs/amem-facts#weave)가 그 발화를 순서대로 묶고 원문 출처를 남깁니다. PL-170은 따로 다루고, 안건이 모호하면 건너뜁니다. 맞춤 플랜과 PoC에서 사용자 동의를 받고 기억 공간별로 켤 수 있습니다. 기본값은 꺼짐입니다.

[Codex 인수인계](https://alprouter.com/docs/amem-agent-plugins#codex)는 별도 옵션입니다. 직접 검토한 작업·결정·다음 할 일을 저장하면 같은 작업 폴더의 새 세션에서 메모를 확인한 뒤 한 번만 불러옵니다.

## 내 서비스에 연결하기

사용하는 언어에 맞춰 0.4.7 패키지 하나를 설치하세요. 활동 표시 미리보기가 필요하면 이 저장소에서 직접 설치하세요.

~~~sh
python -m pip install alprouter-amem==0.4.7
# 또는
npm install @alprouter/amem@0.4.7
~~~

조직에서 Amem을 활성화하고 [프로젝트 키](https://alprouter.com/keys/new?purpose=amem)를 만드세요. `ALPROUTER_API_KEY`는 서버 환경에 두고 `AMEM_SUBJECT_ID`에는 인증한 사용자에게 발급한 고정 식별자를 사용하세요. 앱은 요청마다 해당 사용자의 프로젝트와 기억 접근 권한을 확인해야 합니다. 아래 예제는 실제 서비스에 요청을 보내며 사용량에 반영됩니다.

### Python으로 결정 저장과 검색

사용자가 저장에 동의한 뒤에만 실행하세요.

~~~python
import os
from datetime import datetime, timezone
from amem_client import AmemClient

memory = AmemClient(os.environ["ALPROUTER_API_KEY"], os.environ["AMEM_SUBJECT_ID"])
memory.add({
    "consent": True,
    "effectiveAt": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
    "facts": [{
        "topic": "build.package-manager",
        "content": "웹 앱의 패키지 관리자는 pnpm으로 정했습니다.",
        "source": "docs/build.md",
    }],
})
matches = memory.search({"query": "웹 앱 패키지 설치할 때 뭘 쓰면 돼?", "limit": 3})
print(len(matches["results"]))
~~~

### JavaScript와 TypeScript에서 조회

Node.js 프로젝트에서 `npm install /absolute/path/to/Amem`을 실행하세요. 앞에서 저장한 기록을 찾으려면 같은 프로젝트와 사용자 식별자를 사용합니다.

~~~js
import { AmemClient } from "@alprouter/amem";

const memory = new AmemClient({
  apiKey: process.env.ALPROUTER_API_KEY,
  subject: process.env.AMEM_SUBJECT_ID,
});
const { fact } = await memory.get({ topic: "build.package-manager" });
console.log(fact?.source);
~~~

## 더 알아보기

- [에이전트 플러그인과 MCP 설정](https://alprouter.com/docs/amem-agent-plugins)
- [검색·이력·출처·삭제](docs/INTEGRATIONS.md#operations)
- [빌드와 테스트 로그 줄이기](docs/INTEGRATIONS.md#reduce-tool-output-before-it-reaches-the-model)
- [편집기 및 음성 서비스 연동](docs/INTEGRATIONS.md)

자동 저장의 기본값은 꺼짐입니다. 기존 ZIP 사용자라면 [전송 범위와 권한 변경](docs/ACTIVITY.ko.md#데이터와-권한)을 먼저 확인하세요. 이 저장소는 0.4.7 SDK와 활동 표시 미리보기를 함께 제공합니다. 패키지로 설치하면 활동 표시는 포함되지 않습니다.

클라이언트는 Python 3.10 이상 또는 Node.js 18 이상을 지원합니다. 개발에는 최신 버전을 권장합니다. [기여 안내](CONTRIBUTING.md)와 [Apache 2.0 라이선스](LICENSE)를 확인하세요.
