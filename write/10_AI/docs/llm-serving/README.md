---
title: LLM 서빙 인프라
tags: [moc, ai, llm-serving, vllm, gaie, lws, modelpack]
status: draft
related:
  - ../README.md
  - ../../ai-keywords.md
  - ../../../08_cloud/docs/kubernetes/scheduling/02-01.GPU%20%EB%85%B8%EB%93%9C%C2%B7Device%20Plugin%C2%B7Container%20Toolkit.md
  - ../../../08_cloud/docs/kubernetes/networking/03-01.Ingress%C2%B7Istio%C2%B7Gateway%20API%20%EC%A0%84%ED%99%98.md
  - ../../../08_cloud/docs/keda/01-01.KEDA%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98%C2%B7ScaledObject%C2%B7Scale-to-Zero.md
updated: 2026-12-30
---

# LLM 서빙 인프라

---

> 온프레미스 및 쿠버네티스 환경에서 LLM 추론 서빙을 운영하는 메모리 산정, 라우팅, 멀티노드 스케줄링, 모델 적재 기준을 정리합니다.

## 번호별 주제

> 앞 번호는 주제 묶음이고 뒤 번호는 읽기 순서입니다. 단일 노드 VRAM 기초에서 다중 파드·멀티노드 서빙으로 이어집니다.

- 01 — GPU LLM 서빙·VRAM·추론 라우팅
  - [LLM 서빙·VRAM·폐쇄망 교체](01-01.LLM%20%EC%84%9C%EB%B9%99%C2%B7VRAM%C2%B7%ED%8F%90%EC%87%84%EB%A7%9D%20%EA%B5%90%EC%B2%B4.md) — VRAM 3요소, 양자화, Prefill/Decode SLO, 폐쇄망 4영역 교체
  - [K8s 추론 라우팅과 멀티노드 서빙·모델 적재](01-02.K8s%20%EC%B6%94%EB%A1%A0%20%EB%9D%BC%EC%9A%B0%ED%8C%85%EA%B3%BC%20%EB%A9%80%ED%8B%B0%EB%85%B8%EB%93%9C%20%EC%84%9C%EB%B9%99%C2%B7%EB%AA%A8%EB%8D%B8%20%EC%A0%81%EC%9E%AC.md) — `InferencePool`, `llm-d`, LWS, `ModelPack`·Dragonfly



## 관련 문서

> 쿠버네티스 GPU 자원, 게이트웨이, 오토스케일링 경계를 맡는 인접 정본입니다.

- [AI 개발 키워드](../../ai-keywords.md) — 9단계 모델 서빙 인프라 키워드 매핑입니다.
- [GPU 노드·Device Plugin·Container Toolkit](../../../08_cloud/docs/kubernetes/scheduling/02-01.GPU%20%EB%85%B8%EB%93%9C%C2%B7Device%20Plugin%C2%B7Container%20Toolkit.md) — GPU 노드 할당·DRA·공유 정본입니다.
- [Ingress·Istio·Gateway API 전환](../../../08_cloud/docs/kubernetes/networking/03-01.Ingress%C2%B7Istio%C2%B7Gateway%20API%20%EC%A0%84%ED%99%98.md) — 일반 HTTP Gateway API 계층 정본입니다.
- [KEDA 아키텍처·ScaledObject·Scale-to-Zero](../../../08_cloud/docs/keda/01-01.KEDA%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98%C2%B7ScaledObject%C2%B7Scale-to-Zero.md) — 외부 큐 기반 오토스케일링 정본입니다.
- [10_AI docs MOC](../README.md) — `10_AI/docs/` 하위 폴더 전체 지도입니다.
