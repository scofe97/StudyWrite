---
title: 10_AI/docs MOC
tags: [moc, ai, ade, docs]
status: draft
related:
  - ../README.md
updated: 2027-01-01
---

# 10_AI/docs
---
> 10_AI 의 정본 노트를 모읍니다. 도구 하나를 설치본 기준으로 끝까지 파고든 노트와, 키워드 표의 단계별 개념 노트가 함께 들어옵니다.

## 이 폴더의 자리

> `07_devops/docs/` 와 같은 규약을 씁니다. 다만 1차 자료가 웹 문서가 아니라 설치본이라는 점이 다릅니다.

모델과 엔지니어링 개념은 단계별 폴더(`model/`·`prompt-context/`·`tool-mcp/`·`agent/` 등)에 벤더 중립으로 씁니다. 그 개념이 실제로 어떻게 구현되는지는 제품마다 다르고, 제품은 버전마다 또 달라집니다. 그래서 제품별 노트는 개념 폴더에 섞지 않고 제품 이름 폴더에 둡니다. 폴더 설계는 [10_AI README 「예정 주제」](../README.md) 에 있습니다.

근거의 성격도 다릅니다. `07_devops/docs/sonarqube/` 는 공식 웹 문서를 정본으로 삼았지만, 제품 노트는 **설치본이 정본**입니다. 설치된 버전의 `--help` 와 실제 출력이 웹 문서보다 항상 더 정확하기 때문입니다.

## 하위 폴더

| 폴더 | 편수 | 다루는 범위 |
|------|------|------------|
| [`claude-code/`](claude-code/) | 13편 | Claude Code 기능 노트 — CLI 옵션 실측(01-01)과, claude-howto 를 바탕으로 한 슬래시 명령·메모리·스킬·서브에이전트·MCP·훅·플러그인·체크포인트·권한·세션·설정 |
| [`herdr/`](herdr/) | 명령·단축키 3편 + 내 설정 2편 | herdr CLI·기본 단축키·reviewr 플러그인 사용법, 그리고 한글 입력·reviewr 1대2 분할 설정과 메인·저장소·작업 세션 운영 규칙 |
| [`agent-skills/`](agent-skills/) | 1편 | 스킬 저장소 설계 — dalcom-skills 와 공개 저장소 여섯 곳을 비교해 저작물·생성물 분리, 검사 규칙 자체 시험, 커밋 관문, 발동 평가까지 다룹니다. [01-01 문서](agent-skills/01-01.dalcom-skills로%20본%20스킬%20저장소%20설계.md) |
| [`agent-harness/`](agent-harness/) | 3편 | 결정적 에이전트 하네스 — `AGENTS.md`·공유 훅·결정적 가드레일(01-01), AI Native 인프라 탐색·자기 교정 루프(01-02), `Agent Sandbox`·`agentgateway` 격리·게이트웨이 경계(02-01) |
| [`agent-platform/`](agent-platform/) | 2편 | K8s 에이전트 실행 플랫폼 — 실행 환경·샌드박스(01-01), AI 에이전트 게이트웨이·신원·인가(02-01) |
| [`browser-agent/`](browser-agent/) | 4편 | 브라우저 에이전트 제어 — Chrome 멀티프로세스·CDP·Target 세션(01-01), 전용 User Data Dir·쿠키 암호화·원격 디버깅 정책(01-02), 접근성 트리·ARIA 스냅샷·Observe-Act 루프(02-01), 신뢰 이벤트·Hit-Test·한글 IME 조합 입력(02-02) |
| [`llm-serving/`](llm-serving/) | 2편 | 온프레미스 LLM 서빙 기초([01-01](llm-serving/01-01.LLM%20%EC%84%9C%EB%B9%99%C2%B7VRAM%C2%B7%ED%8F%90%EC%87%84%EB%A7%9D%20%EA%B5%90%EC%B2%B4.md))와 K8s 추론 라우팅·멀티노드 서빙·모델 적재([01-02](llm-serving/01-02.K8s%20%EC%B6%94%EB%A1%A0%20%EB%9D%BC%EC%9A%B0%ED%8C%85%EA%B3%BC%20%EB%A9%80%ED%8B%B0%EB%85%B8%EB%93%9C%20%EC%84%9C%EB%B9%99%C2%B7%EB%AA%A8%EB%8D%B8%20%EC%A0%81%EC%9E%AC.md)) |

## 경계 기준

모델의 능력과 API 동작은 개념 폴더가, 에이전트를 굴리는 도구의 상태 모델과 명령 표면은 제품 폴더가 맡습니다. 특정 언어·프레임워크에 종속된 AI 연동(Spring AI 등)은 해당 카테고리로 보냅니다.

온프레미스·쿠버네티스 추론 서빙 정본은 [`llm-serving/`](llm-serving/) 에서 vLLM 기준으로 다룹니다. MLOps 플랫폼인 Kubeflow(Pipelines·Training Operator/Trainer·Katib 등)는 모델을 만드는 축입니다. 그래서 전용 제품 폴더를 두지 않고 [AI 학습 로드맵](../ai-keywords.md) 9단계에 이름과 자리만 기록합니다. Knative Serving 기반 표준 추론 서빙 계층인 KServe 도 같은 표의 선택 항목으로만 둡니다.
