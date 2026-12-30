---
title: "Spring Batch"
tags: [moc, spring-batch, spring-batch-6, kubernetes, cronjob, metadata, batch]
status: draft
source:
  - https://docs.spring.io/spring-batch/reference/6.0/domain.html
  - https://docs.spring.io/spring-batch/reference/6.0/job/configuring-operator.html
  - https://docs.spring.io/spring-batch/reference/6.0/job/advanced-meta-data.html
  - https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/
related:
  - ../../README.md
  - ../../spring-keywords.md
  - ../actuator/README.md
  - ../../05_aop/01-02.%EC%8A%A4%ED%94%84%EB%A7%81%20%EC%8A%A4%EC%BC%80%EC%A4%84%EB%A7%81%20%E2%80%94%20%40Scheduled%EC%97%90%EC%84%9C%20Quartz%EA%B9%8C%EC%A7%80.md
  - ../../../06_observability/docs/exporters/02-02.Pushgateway%EC%99%80%20%EB%8B%A8%EB%AA%85%20%EB%B0%B0%EC%B9%98%20%EB%A9%94%ED%8A%B8%EB%A6%AD%C2%B7%EB%AF%B8%EC%8B%A4%ED%96%89%20%EA%B2%BD%EB%B3%B4.md
  - ../../../08_cloud/book/kubernetes-in-action/18-03.work%20queue%C2%B7pod%20%ED%86%B5%EC%8B%A0%C2%B7sidecar%C2%B7CronJob.md
updated: 2026-12-30
review:
  status: pending
---

# Spring Batch
---

> Spring Batch 6.0과 Kubernetes `CronJob` 기준의 배치 실행 격리, 메타DB 상태 전이, 스테이징 격리, 협력적 중단과 업그레이드 계약을 번호 묶음으로 모읍니다. `ItemReader`·`ItemWriter` 구현 세부가 아니라 운영·제어 경계를 다룹니다.

## 번호별 주제

> 현재 파일이 있는 `01` 묶음은 배치 운영 아키텍처와 메타DB·중단 제어를 다룹니다.

- `01` 운영·메타DB·중단 제어: 단명 컨테이너 격리, 재시작 계약, 스테이징 격리, 협력적 중단과 `SIGTERM` 처리, 4·5→6 업그레이드 제약을 다룹니다([01-01](./01-01.Spring%20Batch%20%EC%9A%B4%EC%98%81%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98%EC%99%80%20%EB%A9%94%ED%83%80DB%C2%B7%EC%A4%91%EB%8B%A8%20%EC%A0%9C%EC%96%B4.md)).



## 다른 문서와의 경계

> 같은 주제를 중복 설명하지 않도록 상주 스케줄링, 단명 배치 메트릭 수집, 일반 메트릭 계측, `CronJob` 리소스 동작은 이웃 문서로 넘깁니다.

- **상주 스케줄링**: `@Scheduled`와 Quartz 클러스터 기본 동작은 [스프링 스케줄링](../../05_aop/01-02.%EC%8A%A4%ED%94%84%EB%A7%81%20%EC%8A%A4%EC%BC%80%EC%A4%84%EB%A7%81%20%E2%80%94%20%40Scheduled%EC%97%90%EC%84%9C%20Quartz%EA%B9%8C%EC%A7%80.md)이 정본입니다.
- **단명 배치 메트릭·경보**: Pushgateway·`textfile` 수집과 미실행·최초 실패 경보는 [02-02](../../../06_observability/docs/exporters/02-02.Pushgateway%EC%99%80%20%EB%8B%A8%EB%AA%85%20%EB%B0%B0%EC%B9%98%20%EB%A9%94%ED%8A%B8%EB%A6%AD%C2%B7%EB%AF%B8%EC%8B%A4%ED%96%89%20%EA%B2%BD%EB%B3%B4.md)가 맡습니다.
- **앱 메트릭·엔진 계측**: Micrometer·Prometheus 계측과 카디널리티 설계는 [actuator](../actuator/README.md)가 맡습니다.
- **Kubernetes `CronJob`**: `CronJob` 기본 동작과 Pod 스케줄링은 [Kubernetes in Action 18-03](../../../08_cloud/book/kubernetes-in-action/18-03.work%20queue%C2%B7pod%20%ED%86%B5%EC%8B%A0%C2%B7sidecar%C2%B7CronJob.md)이 맡습니다.



## 관련 문서

- [09_spring 통합 MOC](../../README.md)
- [Spring 개발 키워드](../../spring-keywords.md)
- [actuator 시리즈](../actuator/README.md)
- [exporters 시리즈](../../../06_observability/docs/exporters/README.md)
