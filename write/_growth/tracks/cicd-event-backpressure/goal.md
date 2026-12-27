# 이벤트 큐·배압·Outbox

> [상위 방향](../../goal.md)(본질 기반 적용)을 이벤트 스트리밍·분산 실행 큐 배압·Outbox 복원력에 적용한 보조 트랙이다.

## 일정

- **예상 기간**: 21d (3주)
- **실제 진행**: 착수 대기 (-)
- **보관 위치**: 완료 후 `write/_growth/tracks/completed/cicd-event-backpressure/` 으로 이동



## 최종 목표

- ZooKeeper 없는 Strimzi KRaft 쿼럼과 `acks=all` 무손실 조건을 설명한다. NFS 공유 스토리지와 Local PV 의 디스크 I/O 경계를 실측으로 가른다.
- 정원(`Quota`) 기반 `FOR UPDATE SKIP LOCKED` 와 낙관적 락 2단계 클레임 상태 머신을 구현한다. Kafka·Redpanda Consumer `pause/resume` 배압 제어를 적용한다.
- Transactional Outbox(Polling 대 CDC)와 Avro 스키마 호환성을 검증한다. 지수 백오프 DLQ 격리와 `traceparent` 전파 공통 모듈을 구현한다.
- 분산 HTTP 타임아웃 고아 작업·Git Lock 재시도 폭풍과 DB 프록시 커넥션 풀 수명 불일치 고착을 재현한다. 증상별로 어느 계층을 점검할지 짚는다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1** | 1주차 (+7d) | - | Strimzi `KafkaNodePool` KRaft `dual-role` 3노드 클러스터(`__cluster_metadata` Raft 쿼럼)를 선언형으로 구축한다. 내부 트랜잭션·오프셋 토픽의 `replication.factor < min.insync.replicas` 쓰기 불능 모순과 `acks=all` 무손실 조건을 깨뜨리기 실험으로 검증한다. 브로커 볼륨을 NFS 공유 스토리지(AIO·`fsync` 지연과 잠금 위험)에서 정적 Local PV(`no-provisioner` + `nodeAffinity`)로 옮겨 디스크 I/O 안정성을 실측한다. |
| **G2** | 2주차 (+14d) | - | 동시 빌드·작업 폭주 시 실행 서버 과부하를 막는 물리 인스턴스 정원(`Quota`) 기반 DB `FOR UPDATE SKIP LOCKED` 와 낙관적 락 2단계 클레임 상태 머신을 구현한다. 폴링 보정·좀비 작업 타임아웃 회수·`4xx`/`5xx` 장애 격리 경로를 테스트로 확인한다. 파티션 키 순서 보장과 Kafka·Redpanda Consumer `pause/resume` 배압 제어(`max.poll.interval.ms` 리밸런싱 방지)를 검증한다. 플러그인·리스너 기반 무수정 빌드 이벤트 수집과 로그 증분 리컨사일을 실행해 확인한다. |
| **G3** | 3주차 (+21d) | - | Transactional Outbox 의 Polling Publisher 와 로그 테일링 CDC 방식을 지연·운영 복잡도 축으로 비교 구현한다. Avro 스키마 호환성 검증, 지수 백오프 DLQ 격리, `traceparent`/`correlationId` 전파 공통 모듈을 통합 테스트로 검증한다. HTTP 타임아웃이 피호출 작업을 취소하지 못해 생기는 고아 파일·Git Lock 재시도 폭풍을 비동기 잡과 중복 실행 가드로 해소한다. DB 프록시 뒤 커넥션 풀 수명(`maxLifetime < wait_timeout`·TCP Keepalive) 불일치 무응답 고착을 재현하고 해소한다. |



## 학습 문서·자료

트랙의 모든 문서를 다 읽지 않는다. 단계별 필수 정본을 먼저 소화하고 선택 문서는 막히거나 보강이 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본)

- **1단계 · Strimzi KRaft·복제 정합성·Local PV 격리 (G1)**
  - [kafka/01-02](../../../04_messaging/docs/kafka/01-02.리더%20선출.md) — KRaft 쿼럼과 ISR 대 Raft 합의 비교
  - [kafka/02-02](../../../04_messaging/docs/kafka/02-02.Producer%20생성과%20전송%20모드.md) — `acks=all` 전송 모드와 재시도 가능 오류 분류
  - [redpanda/01-01](../../../04_messaging/docs/redpanda/01-01.Redpanda%20아키텍처.md) — Raft 기반 브로커와 스토리지 I/O 격리 비교
  - [kubernetes-in-action/10-02](../../../08_cloud/book/kubernetes-in-action/10-02.정적%20프로비저닝과%20node-local%20볼륨.md) — `no-provisioner` 정적 Local PV 와 `nodeAffinity` 바인딩
  - [kubernetes/storage/01-01](../../../08_cloud/docs/kubernetes/storage/01-01.NFS%20CSI·PVC%20수명·불변성.md) — NFS 공유 스토리지의 권한·잠금·내구성 한계
  - `04_messaging/docs/kafka/strimzi-kraft-local-pv.md` (작성 예정) — Strimzi KRaft·Local PV 실측
- **2단계 · 분산 실행 큐 정원 제어·Consumer 배압 (G2)**
  - [rdbms/01-02](../../../05_data/docs/rdbms/01-02.행%20잠금·데드락%20탐지와%20동시성%20경합%20진단.md) — `FOR UPDATE SKIP LOCKED` 행 잠금 선택자와 경합 진단
  - [jpa/04-02](../../../05_data/03_persistence/jpa/04-02.낙관적%20비관적%20락.md) — 2단계 클레임 상태 전이의 낙관적 락 충돌 방어
  - [kafka/02-03](../../../04_messaging/docs/kafka/02-03.Producer%20파티셔너.md) — 파티션 키 기반 순서 보장 경계
  - [kafka/03-04](../../../04_messaging/docs/kafka/03-04.Consumer%20poll%20루프와%20종료.md) — `poll()` 하트비트·`max.poll.interval.ms` 와 리밸런싱 경계
  - [spring-kafka/01-02](../../../04_messaging/docs/spring-kafka/01-02.Spring%20Kafka%20운영%20고급.md) — Consumer `pause/resume` 배압 제어와 런타임 동시성 조절
  - [jenkins/05-03](../../../07_devops/docs/jenkins/05-03.전역%20Hook·Listener·Extension%20Point.md) — 파이프라인 무수정 전역 리스너 기반 빌드 이벤트 수집
  - [jenkins/08-01](../../../07_devops/docs/jenkins/08-01.REST%20API%20로%20빌드를%20부르고%20추적하기.md) — 큐 아이템 추적·폴링 보정·완료 판정 경계
  - `04_messaging/docs/kafka/queue-backpressure.md` (작성 예정) — 정원 2단계 클레임·배압·리컨사일
- **3단계 · Outbox·Avro 계약·타임아웃/커넥션 풀 복원력 (G3)**
  - [consistency/02-01](../../../04_messaging/docs/consistency/02-01.Outbox.md) — DB 트랜잭션과 메시지 발행 원자성 설계
  - [consistency/02-03](../../../04_messaging/docs/consistency/02-03.Outbox%20변종%20비교.md) — Polling Publisher 대 로그 테일링 CDC 비교
  - [contract/01-03](../../../04_messaging/docs/contract/01-03.Avro.md) — Avro 이진 직렬화와 Confluent Wire Format
  - [contract/02-02](../../../04_messaging/docs/contract/02-02.Avro%20스키마%20진화%20패턴.md) — 스키마 호환성 모드와 필드 진화 검증
  - [contract/03-01](../../../04_messaging/docs/contract/03-01.분산%20추적·Baggage·라우팅%20헤더.md) — Outbox·Kafka 전 구간 `traceparent`·상관 ID 전파
  - [spring-kafka/01-01](../../../04_messaging/docs/spring-kafka/01-01.Kafka%20공통%20정책%20스타터%20패턴.md) — DLQ·백오프·추적 전파 공통 모듈 구성
  - [error-handling/02-02](../../../04_messaging/docs/error-handling/02-02.Retry%20Storm%20방지%20—%20백오프%20jitter·동시성%20제한·서킷.md) — 지수 백오프·DLQ 격리와 재시도 폭풍 차단
  - [edd/05-03](../../../03_architecture/05_edd/05-03.202%20Accepted%20+%20Polling%20패턴.md) — HTTP 타임아웃 고아 작업을 막는 비동기 잡 전환
  - [connection-pool/01-02](../../../05_data/docs/connection-pool/01-02.getConnection·HouseKeeper·maxLifetime.md) — `maxLifetime` 만료와 소프트 퇴출 경로
  - [connection-pool/01-03](../../../05_data/docs/connection-pool/01-03.wait_timeout·idle%20timeout·TCP%20keepalive.md) — DB 프록시 `wait_timeout`·TCP Keepalive 정렬

### 선택 문서 (막힐 때·심화 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| Strimzi·Tempo 참조 | [aic/08-01](../../../07_devops/book/aic_ai-infra-claude/08-01.Kafka%20이벤트%20드리븐과%20Tempo%20분산%20트레이싱.md) | Strimzi `KafkaNodePool` KRaft 매니페스트와 트레이싱 연동 예제를 볼 때 |
| Outbox 폴링 튜닝 | [consistency/02-05](../../../04_messaging/docs/consistency/02-05.Outbox%20폴러%200건%20SELECT%20와%20polling%20cadence.md) | Polling Publisher 의 빈 조회 부하와 주기 튜닝을 검토할 때 |
| Poison Message 격리 | [error-handling/02-01](../../../04_messaging/docs/error-handling/02-01.Poison%20Message%20처리%20—%20DLT%20흡수의%20한계와%20격리%20큐.md) | 독성 메시지가 파티션 소비를 막을 때 격리 큐 분리 기준을 볼 때 |
| 풀 고갈·타임아웃 정렬 | [connection-pool/01-04](../../../05_data/docs/connection-pool/01-04.커넥션%20풀%20고갈%20진단과%20타임아웃·풀러%20경계.md) | 풀 고갈 원인과 계층별 타임아웃 정렬을 현장 진단할 때 |
| 분산 추적·SLO 연계 | [observability-slo](../observability-slo/goal.md) | `traceparent` 계측을 LGTM·Tempo·SLO 경보로 확장할 때 |
| 미검증 요약(`_digest`) | [프로덕션 장애 4대 함정](../../../_digest/spring/2026-11-15_프로덕션_장애_4대_함정_프록시_MDL_GC_OOMKill.md) | 프록시·잠금 장애의 큰 그림만 훑을 때(근거로 인용하지 않는다) |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - Strimzi Operator Docs (`KafkaNodePool`·KRaft 모드·Storage `jbod`/Local PV)
  - Apache Kafka Docs (KIP-500 KRaft·`min.insync.replicas`·`acks=all`·`max.poll.interval.ms`)
  - Apache Avro Specification & Confluent Schema Registry Compatibility Rules
  - W3C Trace Context Specification (`traceparent`·`tracestate`)
  - PostgreSQL / MySQL Locking Docs (`FOR UPDATE SKIP LOCKED`) & HikariCP Configuration Docs
- **실습·구현 저장소**
  - `k8s-practice-manifest` `labs/event-backpressure/` (구현 예정) — KRaft·Local PV·장애 주입
  - `k8s-practice-app` `event-backpressure/` (구현 예정) — 클레임 큐·배압·Outbox·Avro 샘플
- **제외 범위**
  - 레거시 ZooKeeper 기반 Kafka 클러스터 운영과 마이그레이션 절차는 제외한다.
  - Kafka Streams·Apache Flink 같은 상태 기반 대규모 스트림 집계 파이프라인은 제외한다.
  - 다중 리전 Active-Active 브로커 복제(MirrorMaker 2)와 운영급 LGTM 경보 스택 구축은 제외한다.



## 공부 방식

설정값만 외우면 복제 불일치·리밸런싱 폭풍·커넥션 고착이 운영에서 연쇄 장애로 터진다. 이를 막으려고 단계마다 장애를 먼저 재현하는 반복을 돈다.

- 예측 먼저: `replication.factor < min.insync.replicas` 동작과 `pause()` 중 하트비트 유지를 적는다. `maxLifetime > wait_timeout` 실패 지점도 미리 예측한다.
- 깨뜨리기 실증: 브로커 1대 중단, NFS 지연 주입, 하위 실행 서버 지연, 프록시 강제 유휴 절단을 직접 일으켜 메트릭과 로그를 남긴다.
- 대안 비교: Polling Outbox 대 CDC, `SKIP LOCKED` 대 분산 락, 동기 HTTP 대 비동기 잡의 경계를 실측 수치로 기록한다.
- 사흘 뒤 복습: 핵심 복원력 경계(KRaft 쿼럼·2단계 클레임·배압·Outbox·커넥션 수명)를 문서 없이 화이트보드 수준으로 설명한다.



## 진행 상태 정본

- `write/_growth/tracks/cicd-event-backpressure/STATE.md` (착수 시 생성)



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/cicd-event-backpressure/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·구현·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
