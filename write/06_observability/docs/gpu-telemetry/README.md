---
title: GPU·AI 관측
tags: [moc, observability, gpu-telemetry, dcgm-exporter, opentelemetry, genai, openinference, langfuse]
status: draft
related:
  - ../README.md
  - ../../README.md
  - ../../observability-keywords.md
  - ../opentelemetry/01-01.OTel%20Operator%20%EC%9E%90%EB%8F%99%EA%B3%84%EC%B8%A1%C2%B7Collector%20%EC%83%98%ED%94%8C%EB%A7%81.md
  - ../../../10_AI/docs/llm-serving/01-02.K8s%20%EC%B6%94%EB%A1%A0%20%EB%9D%BC%EC%9A%B0%ED%8C%85%EA%B3%BC%20%EB%A9%80%ED%8B%B0%EB%85%B8%EB%93%9C%20%EC%84%9C%EB%B9%99%C2%B7%EB%AA%A8%EB%8D%B8%20%EC%A0%81%EC%9E%AC.md
updated: 2027-01-01
---

# GPU·AI 관측

---

> GPU 하드웨어 지표 수집과 OpenTelemetry GenAI·OpenInference 추적, Langfuse v4 기반 LLM·에이전트 관측 파이프라인을 다룹니다.

## 번호별 주제

> 앞 번호는 주제 묶음이고 뒤 번호는 묶음 안의 읽기 순서입니다.

- 01 GPU 메트릭과 LLM·에이전트 관측
  - [DCGM Exporter·GPU 메트릭과 LLM·에이전트 관측](01-01.DCGM%20Exporter%C2%B7GPU%20%EB%A9%94%ED%8A%B8%EB%A6%AD%EA%B3%BC%20LLM%C2%B7%EC%97%90%EC%9D%B4%EC%A0%84%ED%8A%B8%20%EA%B4%80%EC%B8%A1.md)
  - `DCGM Exporter` DaemonSet·MIG 라벨, `OTel GenAI`·`OpenInference` 추적 분기, `Langfuse` v4 셀프호스팅과 `MLflow` 경계



## 관련 문서

> GPU·AI 관측이 연결되는 계측, 서빙, GPU 할당 인접 정본입니다.

- [관측 공식 문서 노트](../README.md) — `docs/` 하위 주제 폴더 전체 지도입니다.
- [06_observability MOC](../../README.md) — 관측성 대분류 목차와 폴더 경계 기준입니다.
- [OTel Operator 자동계측·Collector 샘플링](../opentelemetry/01-01.OTel%20Operator%20%EC%9E%90%EB%8F%99%EA%B3%84%EC%B8%A1%C2%B7Collector%20%EC%83%98%ED%94%8C%EB%A7%81.md) — 일반 OTel Collector 샘플링과 보호 가드 정본입니다.
- [K8s 추론 라우팅과 멀티노드 서빙·모델 적재](../../../10_AI/docs/llm-serving/01-02.K8s%20%EC%B6%94%EB%A1%A0%20%EB%9D%BC%EC%9A%B0%ED%8C%85%EA%B3%BC%20%EB%A9%80%ED%8B%B0%EB%85%B8%EB%93%9C%20%EC%84%9C%EB%B9%99%C2%B7%EB%AA%A8%EB%8D%B8%20%EC%A0%81%EC%9E%AC.md) — LLM 서빙 지표 기반 KEDA 확장과 추론 라우팅 정본입니다.
- [GPU 노드·Device Plugin·Container Toolkit](../../../08_cloud/docs/kubernetes/scheduling/02-01.GPU%20%EB%85%B8%EB%93%9C%C2%B7Device%20Plugin%C2%B7Container%20Toolkit.md) — GPU 노드 할당과 DRA·공유 정본입니다.
