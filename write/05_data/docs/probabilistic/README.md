---
title: 05_data/docs/probabilistic — 확률적 자료구조와 스트림 추정
tags: [moc, data, probabilistic, count-min-sketch, top-k, bloom-filter, hyperloglog]
status: draft
related:
  - ../README.md
  - ../../README.md
  - ../caching/README.md
  - ./01-01.Count-Min%20Sketch%C2%B7Top-K%20%EC%8A%A4%ED%8A%B8%EB%A6%BC%20%EB%B9%88%EB%8F%84%20%EC%B6%94%EC%A0%95.md
updated: "2027-01-01"
---

# 확률적 자료구조와 스트림 추정

---

> 고카디널리티 스트림에서 고정 상한 메모리로 빈도, 상위 항목, 멤버십, 카디널리티, 분위수를 근사 추정하는 자료구조와 운영 경계를 정리합니다.

## 번호별 주제

> 01 번대는 스트림 빈도와 Heavy Hitter 추정을 다루며, 02~03 번대는 멤버십 필터와 카디널리티·분위수 추정 후보입니다.

- `01` 빈도·Top-K — [Count-Min Sketch·Top-K](./01-01.Count-Min%20Sketch%C2%B7Top-K%20%EC%8A%A4%ED%8A%B8%EB%A6%BC%20%EB%B9%88%EB%8F%84%20%EC%B6%94%EC%A0%95.md) (1편)에서 행렬 오차, HeavyKeeper, 감쇠 경계를 다룹니다.
- `02` 멤버십 필터 (예정 후보) — Bloom Filter, Counting Bloom Filter, Cuckoo Filter를 다룹니다. 위양성률, 삭제 조건, 메모리 효율을 비교할 예정입니다.
- `03` 카디널리티·분위수 추정 (예정 후보) — HyperLogLog 고유 원소 추정과 t-digest·DDSketch를 다룹니다. 스트림 분위수 오차 경계를 정리할 예정입니다.



## 키워드 판정과 작성 후보

> `data-keywords.md` 9단계 확률적 자료구조 행 전수를 기준으로 기존 정본과 본 폴더 작성 후보를 갈랐습니다.

| 묶음 | 키워드 항목 | 판정 | 정본 또는 예정 후보 | 1차 자료 후보 |
|---|---|---|---|---|
| `01` | 카운트 민 스케치 · 탑K | 이미 있음 | [01-01.Count-Min Sketch·Top-K 스트림 빈도 추정](./01-01.Count-Min%20Sketch%C2%B7Top-K%20%EC%8A%A4%ED%8A%B8%EB%A6%BC%20%EB%B9%88%EB%8F%84%20%EC%B6%94%EC%A0%95.md) | Cormode & Muthukrishnan (2005), HeavyKeeper (2018), Redis CMS·Top-K 문서 |
| `02` | 블룸 필터 | 다른 곳 정본 + 승격 후보 | [ByteByteGo 08-01](../../../03_architecture/book/bytebytego-system-design/08-01.%ED%8A%B8%EC%9C%84%ED%84%B0%20%ED%83%80%EC%9E%84%EB%9D%BC%EC%9D%B8%C2%B7%EA%B5%AC%EA%B8%80%20%EB%8F%85%EC%8A%A4%20%EB%8F%99%EC%8B%9C%20%ED%8E%B8%EC%A7%91%C2%B7%EC%8A%AC%EB%9E%99%20%EC%95%8C%EB%A6%BC%20%ED%8C%90%EC%A0%95%C2%B7%ED%81%AC%EB%A1%A4%EB%9F%AC%20%EC%A4%91%EB%B3%B5%20%EC%A0%9C%EA%B1%B0%EB%8A%94%20%ED%8C%AC%EC%95%84%EC%9B%83%C2%B7OT%C2%B7%ED%9D%90%EB%A6%84%EB%8F%84%C2%B7%EB%B8%94%EB%A3%B8%20%ED%95%84%ED%84%B0%EB%A1%9C%20%ED%91%BC%EB%8B%A4.md) (임시 정본), 추후 `02-01` 통합 후보 | Bloom (1970), Redis Bloom Filter 문서 |
| `02` | 카운팅 블룸 필터 · 쿠쿠 필터 | 후보 | `02-01` 멤버십 필터 — Bloom·Counting Bloom·Cuckoo | Fan et al. (2014) Cuckoo Filter, Redis Cuckoo Filter 문서 |
| `03` | 하이퍼로그로그 | 후보 | `03-01` 카디널리티·분위수 — HyperLogLog·t-digest·DDSketch | Flajolet et al. (2007), Heule et al. (2013), Redis HyperLogLog 문서 |
| `03` | 퀀타일 추정 | 다른 곳 정본 + 보강 후보 | [Go NPG 13-03](../../../02_os/book/npg_network-programming-with-go/13-03.%EB%A9%94%ED%8A%B8%EB%A6%AD%EC%9D%80%20%EC%B9%B4%EC%9A%B4%ED%84%B0%C2%B7%EA%B2%8C%EC%9D%B4%EC%A7%80%C2%B7%ED%9E%88%EC%8A%A4%ED%86%A0%EA%B7%B8%EB%9E%A8%EC%9C%BC%EB%A1%9C%20%EC%84%9C%EB%B2%84%EB%A5%BC%20%EC%9E%AC%EA%B3%A0%20Prometheus%20%EA%B0%80%20%EA%B7%B8%20%EA%B0%92%EC%9D%84%20%EA%B8%81%EC%96%B4%20%EA%B0%84%EB%8B%A4.md) · [Coordinated Omission](../../../02_os/docs/performance/01-01.Coordinated%20Omission%EA%B3%BC%20%EA%BC%AC%EB%A6%AC%20%EC%A7%80%EC%97%B0%20%EC%B8%A1%EC%A0%95.md), 추후 `03-01` 스트림 스케치 확장 | Dunning (t-digest), Masson et al. (DDSketch) |



## 관련 문서

- [docs MOC](../README.md) — 05_data/docs 폴더 규칙과 전체 목록
- [05_data MOC](../../README.md) — 데이터 카테고리 전체 지도
- [캐싱 전략](../caching/01-01.%EC%BA%90%EC%8B%B1%20%EC%A0%84%EB%9E%B5.md) — 로컬 캐시(Caffeine) 배경과 Hot Key·스탬피드 대응
- [분산 속도 제한과 429·limit_req·stick-table](../../../02_os/docs/proxy/01-09.%EB%B6%84%EC%82%B0%20%EC%86%8D%EB%8F%84%20%EC%A0%9C%ED%95%9C%EA%B3%BC%20429%C2%B7limit_req%C2%B7stick-table.md) — 프록시 정확 카운터와 확률적 빈도 추정의 적용 경계
- [DDIA 12-03 스트림 처리 — CEP·윈도우·조인](../../book/designing-data-intensive-applications/12-03.%EC%8A%A4%ED%8A%B8%EB%A6%BC%20%EC%B2%98%EB%A6%AC%20%E2%80%94%20CEP%C2%B7%EC%9C%88%EB%8F%84%EC%9A%B0%C2%B7%EC%A1%B0%EC%9D%B8.md) — 스트림 윈도우와 상태 관리 이론 정본
