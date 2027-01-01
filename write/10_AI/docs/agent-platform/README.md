---
title: 에이전트 실행 플랫폼
tags: [moc, ai, agent-platform, agent-sandbox, agent-substrate, opensandbox, openshell, agentgateway, spiffe, keycloak]
status: draft
related:
  - ../README.md
  - ../../ai-keywords.md
  - ../../../02_os/docs/virtualization/03-02.Kata%20Containers%C2%B7gVisor%EC%99%80%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EC%83%8C%EB%93%9C%EB%B0%95%EC%8B%B1.md
  - ../../../08_cloud/book/istio-in-action/00-03.%EB%B6%80%EB%A1%9D%20%E2%80%94%20%EC%8B%A0%EC%9B%90%20%EB%AC%B8%EC%84%9C%EB%A5%BC%20%EB%A7%8C%EB%93%9C%EB%8A%94%20%EB%84%A4%20%EA%B7%9C%EA%B2%A9.md
updated: 2027-01-01
---

# 에이전트 실행 플랫폼

---

> 쿠버네티스 위에서 AI 에이전트를 격리 실행하고 외부 모델·도구·에이전트 호출과 신원·인가를 통제하는 기준을 정리합니다.

## 번호별 주제

> 번호는 주제 묶음이며, `gVisor`·`Kata Containers` 내부 원리와 GAIE 추론 풀 내부는 인접 정본으로 위임합니다.

- 01 — K8s 에이전트 실행 환경·샌드박스
  - [K8s 에이전트 실행 환경·샌드박스](01-01.K8s%20%EC%97%90%EC%9D%B4%EC%A0%84%ED%8A%B8%20%EC%8B%A4%ED%96%89%20%ED%99%98%EA%B2%BD%C2%B7%EC%83%8C%EB%93%9C%EB%B0%95%EC%8A%A4.md)
  - 5층 실행 구조, `Agent Sandbox`·`Agent Substrate`·`OpenSandbox`·`OpenShell`, AI Conformance `workload_sandboxing`
- 02 — AI 에이전트 게이트웨이·신원·인가
  - [AI 에이전트 게이트웨이·신원·인가](02-01.AI%20%EC%97%90%EC%9D%B4%EC%A0%84%ED%8A%B8%20%EA%B2%8C%EC%9D%B4%ED%8A%B8%EC%9B%A8%EC%9D%B4%C2%B7%EC%8B%A0%EC%9B%90%C2%B7%EC%9D%B8%EA%B0%80.md)
  - `agentgateway`·`Agent Router`·`LiteLLM`·`NeMo Guardrails`, A2A·MCP 서버 운영, `SPIFFE/SPIRE`·`Keycloak` OAuth 2.1



## 관련 문서

> 실행 플랫폼이 맞닿는 가상화, 신원 규격, 추론 서빙 인접 정본입니다.

- [AI 개발 키워드](../../ai-keywords.md) — 3·7단계 에이전트 규약·실행 격리·게이트웨이 키워드 매핑입니다.
- [Kata Containers·gVisor와 컨테이너 샌드박싱](../../../02_os/docs/virtualization/03-02.Kata%20Containers%C2%B7gVisor%EC%99%80%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EC%83%8C%EB%93%9C%EB%B0%95%EC%8B%B1.md) — 커널 격리 런타임과 `RuntimeClass` 내부 원리 정본입니다.
- [부록 — 신원 문서를 만드는 네 규격](../../../08_cloud/book/istio-in-action/00-03.%EB%B6%80%EB%A1%9D%20%E2%80%94%20%EC%8B%A0%EC%9B%90%20%EB%AC%B8%EC%84%9C%EB%A5%BC%20%EB%A7%8C%EB%93%9C%EB%8A%94%20%EB%84%A4%20%EA%B7%9C%EA%B2%A9.md) — SPIFFE ID·SVID·Workload API 규격 정본입니다.
- [LLM 서빙 인프라](../llm-serving/README.md) — GAIE `InferencePool`·`llm-d` 추론 라우팅과 멀티노드 서빙 정본입니다.
- [10_AI docs MOC](../README.md) — `10_AI/docs/` 하위 폴더 전체 지도입니다.
