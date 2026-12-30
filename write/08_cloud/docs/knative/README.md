---
title: Knative 공식문서 정독
tags: [moc, cloud, kubernetes, knative, serverless, serving, eventing, official-docs]
status: draft
related:
  - ../README.md
  - ../../README.md
  - ../../k8s-keywords.md
  - ../keda/README.md
  - ../istio/README.md
  - ../kubernetes/networking/03-01.Ingress%C2%B7Istio%C2%B7Gateway%20API%20%EC%A0%84%ED%99%98.md
  - ../../book/kubernetes-patterns/29-01.Elastic%20Scale%20%E2%80%94%20%EB%B6%80%ED%95%98%EC%97%90%20%EB%A7%9E%EC%B6%B0%20%EC%84%B8%20%EC%B0%A8%EC%9B%90%EC%9C%BC%EB%A1%9C%20%EC%9E%90%EB%8F%99%20%ED%99%95%EC%9E%A5.md
updated: 2026-12-30
---

# Knative 공식문서 정독

---

> Knative v1.24 공식 문서를 1차 자료로 삼아 Serving 요청 기반 실행 모델과 Eventing 이벤트 라우팅 원리를 정리합니다.

## 번호별 주제

> Serving 은 01장, Eventing 은 02장으로 나누어 핵심 리소스에서 운영 제어 순서로 구성했습니다.

- **01 Serving**:
  - [01-01](01-01.Knative%20Serving%C2%B7%EB%B6%88%EB%B3%80%20Revision%EA%B3%BC%20%ED%8A%B8%EB%9E%98%ED%94%BD%20%EB%B6%84%ED%95%A0.md)에서 `Service` 4계층 분해와 불변 `Revision`, 가중치·태그 트래픽 분할, 네트워킹 어댑터를 다룹니다.
  - [01-02](01-02.KPA%20%EC%98%A4%ED%86%A0%EC%8A%A4%EC%BC%80%EC%9D%BC%EB%A7%81%C2%B7Scale-to-Zero%EC%99%80%20Activator%20%EA%B2%BD%EB%A1%9C.md)에서 KPA(Knative Pod Autoscaler) 동시성 확장, Scale-to-Zero, Activator 경로를 다룹니다.
- **02 Eventing**:
  - [02-01](02-01.Knative%20Eventing%C2%B7CloudEvents%EC%99%80%20Source%C2%B7Broker%C2%B7Trigger.md)에서 CloudEvents 표준 규격과 `Source`·`Broker`·`Trigger` 기반 이벤트 배선 구조를 다룹니다.
  - [02-02](02-02.Eventing%20%EC%A0%84%EB%8B%AC%20%EB%B3%B4%EC%9E%A5%C2%B7%EB%B0%B1%EC%98%A4%ED%94%84%20%EC%9E%AC%EC%8B%9C%EB%8F%84%EC%99%80%20DeadLetterSink.md)에서 최소 한 번 전달 보장과 지수 백오프 재시도, `DeadLetterSink` 장애 격리를 다룹니다.



## 관련 문서

- [08_cloud/docs MOC](../README.md) — 제품별 폴더 규칙과 전체 문서 목록
- [08_cloud MOC](../../README.md) — 클라우드 대분류 지도와 경계 기준
- [k8s-keywords.md](../../k8s-keywords.md) — Kubernetes 키워드 연결표
- [KEDA 공식문서](../keda/README.md) — 외부 큐·메트릭 pull 방식 오토스케일링과 Scale-to-Zero
- [Istio 공식문서](../istio/README.md) — 서비스 메시 `VirtualService` 라우팅과 mTLS 정책
- [Ingress·Istio·Gateway API 전환](../kubernetes/networking/03-01.Ingress%C2%B7Istio%C2%B7Gateway%20API%20%EC%A0%84%ED%99%98.md) — 일반 Kubernetes 진입 계층 비교
- [Elastic Scale](../../book/kubernetes-patterns/29-01.Elastic%20Scale%20%E2%80%94%20%EB%B6%80%ED%95%98%EC%97%90%20%EB%A7%9E%EC%B6%B0%20%EC%84%B8%20%EC%B0%A8%EC%9B%90%EC%9C%BC%EB%A1%9C%20%EC%9E%90%EB%8F%99%20%ED%99%95%EC%9E%A5.md) — HPA·Knative·KEDA 수평 확장 개관
