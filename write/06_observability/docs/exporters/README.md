---
title: 06_observability/docs/exporters — Exporter 운영
tags: [moc, observability, prometheus, exporter, mysqld-exporter, blackbox-exporter, synthetic-monitoring, pushgateway]
status: draft
related:
  - ../README.md
  - ../../README.md
  - ../../observability-keywords.md
  - ../../book/mastering_prometheus/08-01.Node%20Exporter%20—%20exporter%20의%20해부와%20collector.md
  - ../foundations/01-01.관측%20기술스택.md
updated: 2026-12-30
---

# Exporter 운영

---

> Prometheus exporter의 멀티 타깃 수집 구조와 최소 권한 계정, 카디널리티 가드, 외부 합성 모니터링 프로브, 단명 배치 메트릭 수집·미실행 경보, 프록시 3종 메트릭 노출 구조와 경보 운영을 다룹니다.

## 번호별 주제

> 앞 번호는 주제 묶음이고 뒤 번호는 묶음 안의 읽기 순서입니다.

- 01 데이터베이스·미들웨어 exporter
  - [01-01.mysqld_exporter 수집 구조와 최소 권한](01-01.mysqld_exporter%20수집%20구조와%20최소%20권한.md) — 멀티 타깃 `/probe`, 최소 권한 계정·`.my.cnf`, 카디널리티 경계와 스크레이프 가드
- 02 합성 모니터링·프로브·배치 exporter
  - [02-01.Blackbox Exporter·합성 모니터링](02-01.Blackbox%20Exporter·합성%20모니터링.md) — `/probe` 4종 모듈, 멀티 타깃 relabeling, 단계별 지연·인증서 만료 알림과 SSRF 방어
  - [02-02.Pushgateway와 단명 배치 메트릭·미실행 경보](02-02.Pushgateway%EC%99%80%20%EB%8B%A8%EB%AA%85%20%EB%B0%B0%EC%B9%98%20%EB%A9%94%ED%8A%B8%EB%A6%AD%C2%B7%EB%AF%B8%EC%8B%A4%ED%96%89%20%EA%B2%BD%EB%B3%B4.md) — 단명 배치 수집 경로(Pushgateway·`textfile`), `honor_labels`·`PUT`/`POST`/`DELETE` 규약, 타임스탬프 게이지·`increase()`/`absent()` 경보
- 03 프록시·로드밸런서 exporter
  - [03-01.프록시 메트릭·Nginx·Envoy·HAProxy exporter](03-01.%ED%94%84%EB%A1%9D%EC%8B%9C%20%EB%A9%94%ED%8A%B8%EB%A6%AD%C2%B7Nginx%C2%B7Envoy%C2%B7HAProxy%20exporter.md) — Nginx `stub_status`·`nginx-prometheus-exporter` 한계와 보완 경로, Envoy `/stats/prometheus`, HAProxy `PROMEX`와 경보식



## 관련 문서

- [관측 공식 문서 노트](../README.md) — docs 하위 주제 폴더 전체 지도
- [06_observability MOC](../../README.md) — 관측성 상위 목차와 폴더 경계 기준
- [08-01.Node Exporter — exporter 의 해부와 collector](../../book/mastering_prometheus/08-01.Node%20Exporter%20—%20exporter%20의%20해부와%20collector.md) — exporter 세 부품과 collector 병렬 실행 원리
- [01-01.관측 기술스택](../foundations/01-01.관측%20기술스택.md) — 신호 생산·수집·저장·시각화 4단계 계층과 신호 흐름
- [01-02.GitOps 시크릿 관리 패턴 비교](../../../07_devops/docs/secrets/01-02.GitOps%20시크릿%20관리%20패턴%20비교.md) — exporter 자격증명의 GitOps·시크릿 볼륨 전달 패턴
