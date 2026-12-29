---
title: "조회 상태 계약과 도메인 회복탄력성"
tags: [moc, architecture, resilience, fail-closed, query-contract, collector]
status: draft
related:
  - ../../README.md
  - ../../architecture-keywords.md
  - ../tradeoff/README.md
  - ../../05_edd/05-03.202%20Accepted%20%2B%20Polling%20패턴.md
  - ../../../06_observability/docs/platform/02-01.메타%20모니터링·Dead%20Man's%20Switch와%20관측%20경로%20분리.md
updated: "2026-12-24"
---

# 조회 상태와 도메인 회복탄력성

---

> 운영 콘솔과 수집 기반 대시보드에서 조회 성공 0건과 조회 실패를 분리하고, 변경 영향도 조회에 도메인 Fail-Closed 경계를 적용하는 설계 원칙을 다룹니다. 서킷브레이커 라이브러리 구현과 관측 스택 내부 구성은 인접 폴더로 나눕니다.

## 번호별 주제

> 01장 한 묶음에서 조회 3상태 계약과 HTTP 200 스키마 검증, 수집기 실패 전파 단절, 변경 영향도 조회의 도메인 Fail-Closed 경계를 다룹니다.

- 01 조회 상태와 Fail-Closed (1편) — [조회 3상태·실패 전파 단절과 도메인 Fail-Closed](./01-01.조회%203상태·실패%20전파%20단절과%20도메인%20Fail-Closed.md): 3상태 계약, 200 스키마 검증, 수집 메타데이터 분리, 도메인 Fail-Closed 경계



## 경계 기준

> 조회 상태 계약과 도메인 실패 정책의 아키텍처 원리만 이 폴더가 맡고, 라이브러리 구현·비동기 프로토콜·관측 스택 운영은 각 정본 폴더에 위임합니다.

- Resilience4j 서킷브레이커·재시도·벌크헤드 라이브러리 구현은 [Resilience4j 개요](../../../09_spring/03_network/resilience/01-01.Resilience4j%20개요%20—%205가지%20모듈과%20도입%20결정.md)가 맡습니다.
- 가용성·확장성·성능·비용 4축 인프라 트레이드오프는 [아키텍처 트레이드오프](../tradeoff/README.md)에 둡니다.
- 비동기 요청의 `202 Accepted` 응답 규격과 폴링·멱등 키 구현은 [202 Accepted + Polling 패턴](../../05_edd/05-03.202%20Accepted%20%2B%20Polling%20패턴.md)에서 다룹니다.
- DB Exporter 수집 신호 분리와 메타 모니터링 운영은 [MySQL Exporter 수집·권한](../../../06_observability/docs/exporters/01-01.mysqld_exporter%20수집%20구조와%20최소%20권한.md)과 [메타 모니터링과 관측 경로 분리](../../../06_observability/docs/platform/02-01.메타%20모니터링·Dead%20Man's%20Switch와%20관측%20경로%20분리.md)가 맡습니다.



## 관련 문서

- [03_architecture MOC](../../README.md) — 아키텍처 카테고리 전체 지도와 하위 폴더 안내
- [아키텍처 개발 키워드](../../architecture-keywords.md) — 설계 원칙·분산 경계·회복탄력성 키워드 표
- [아키텍처 트레이드오프](../tradeoff/README.md) — 가용성·확장성·성능·비용 4축 의사결정 원리
- [프론트엔드와 백엔드의 책임 경계](../../03_distributed/01-05.프론트엔드와%20백엔드의%20책임%20경계.md) — 단일 진실 공급원과 액션 가능 여부의 서버 판정
- [Resilience4j 개요](../../../09_spring/03_network/resilience/01-01.Resilience4j%20개요%20—%205가지%20모듈과%20도입%20결정.md) — Spring Boot 애플리케이션의 서킷브레이커·재시도 모듈 선택
