---
title: CKS Study Guide — 정독 인덱스
tags: [moc, study-index, book, cks, kubernetes-security, cluster-hardening, certification]
status: draft
source:
  - 《Certified Kubernetes Security Specialist (CKS) Study Guide》(Benjamin Muschko, O'Reilly, 2023, ISBN 978-1098132972) — 1판 (2판 존재는 확인 안 됨)
  - 챕터 PDF 폴더 — GoogleDrive/내 드라이브/book/Certified Kubernetes Security Specialist (CKS) Study Guide/ (7개 장 + 부록)
  - https://lovereading.co.uk/book/9781098132972/isbn/Certified-Kubernetes-Security-Specialist-CKS-Study-Guide-by-Benjamin-Muschko.html  # 저자·출판사·ISBN·출판일 2023-06-23 확인 (2026-11-05 조회)
  - https://www.cncf.io/blog/2023/02/01/kubernetes-and-cloud-security-associate-kcsa-certification-coming-in-q3-2023/  # KCSA 발표 2023-02-01, 정식 출시는 2023 3분기 예고 (2026-11-05 조회)
  - https://training.linuxfoundation.org/blog/kubernetes-and-cloud-native-security-associate-kcsa-launches/  # KCSA 출시 보도자료 2024-02-27 (2026-11-05 조회)
related:
  - ../container-security/README.md
  - ../kubernetes-in-action/README.md
  - ../kubernetes-up-and-running/README.md
  - ../../k8s-keywords.md
  - ../../README.md
learning:
  topic: cks-study-guide
  scope: durable
  level: 입문
  last_verified: 2027-01-02
  blocked_count: 2
  next_lesson: "02·03장 Phase 3 실습 4묶음(순서 C→B→A→D, 처음부터 기존 GCP kubeadm 클러스터 w21 통일 — 사용자 결정, VM 추후 기동) 진행 + 03-02 잔여 막힘 축(1년 연장 구형 클라이언트 호환성 이유·파드 삭제 60초 유예 대 10초 성공 캐시·ClusterConfiguration 덮어쓰기) 실측 정착 (ZPD 입문 유지 — 2027-01-01~02 03-02 지연 검증 2문항 중 2부분 막힘, 직전 [고확신 오답] 2건 교정 통과)"
  updated: 2027-01-02
updated: 2027-01-02
---

# CKS Study Guide — 정독 인덱스

《Certified Kubernetes Security Specialist (CKS) Study Guide》(Benjamin Muschko, O'Reilly, 2023)를 장 단위로 정독한 노트입니다.

클러스터 운영자가 시험 실기처럼 하드닝 절차를 직접 치는 관점을 다룹니다. 독자는 CKA 수준의 운영 지식을 갖췄다고 보고, 겹치는 기초는 반복하지 않습니다.[^author]

이 폴더에는 CKS 고유 내용만 둡니다. 격리·공급망·탐지의 원리는 아래 형제 노트에 맡깁니다.

## 작성된 정독 노트

11편 모두 작성했습니다. 편 번호는 장 번호(NN)와 장 안의 순서(MM)입니다.

| 편 | 노트 | 다루는 내용 |
|----|------|------------|
| 01-01 | [01-01.CKS 시험의 범위와 준비 — 자격증 경로·출제 도메인·시험 환경](./01-01.CKS%20%EC%8B%9C%ED%97%98%EC%9D%98%20%EB%B2%94%EC%9C%84%EC%99%80%20%EC%A4%80%EB%B9%84%20%E2%80%94%20%EC%9E%90%EA%B2%A9%EC%A6%9D%20%EA%B2%BD%EB%A1%9C%C2%B7%EC%B6%9C%EC%A0%9C%20%EB%8F%84%EB%A9%94%EC%9D%B8%C2%B7%EC%8B%9C%ED%97%98%20%ED%99%98%EA%B2%BD.md) | 자격증 경로, 출제 도메인과 비중, 시험 환경 |
| 02-01 | [02-01.클러스터 경계 세우기 — NetworkPolicy·CIS 벤치마크·TLS Ingress](./02-01.%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0%20%EA%B2%BD%EA%B3%84%20%EC%84%B8%EC%9A%B0%EA%B8%B0%20%E2%80%94%20NetworkPolicy%C2%B7CIS%20%EB%B2%A4%EC%B9%98%EB%A7%88%ED%81%AC%C2%B7TLS%20Ingress.md) | NetworkPolicy, kube-bench로 CIS 벤치마크 점검, Ingress TLS |
| 02-02 | [02-02.노드와 접근 지점 지키기 — 메타데이터·바이너리 검증](./02-02.%EB%85%B8%EB%93%9C%EC%99%80%20%EC%A0%91%EA%B7%BC%20%EC%A7%80%EC%A0%90%20%EC%A7%80%ED%82%A4%EA%B8%B0%20%E2%80%94%20%EB%A9%94%ED%83%80%EB%8D%B0%EC%9D%B4%ED%84%B0%C2%B7%EB%B0%94%EC%9D%B4%EB%84%88%EB%A6%AC%20%EA%B2%80%EC%A6%9D.md) | 노드 포트 점검, 메타데이터 서버 접근 차단, 플랫폼 바이너리 체크섬 검증 |
| 03-01 | [03-01.클러스터 굳히기 — API 접근·CSR·RBAC](./03-01.%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0%20%EA%B5%B3%ED%9E%88%EA%B8%B0%20%E2%80%94%20API%20%EC%A0%91%EA%B7%BC%C2%B7CSR%C2%B7RBAC.md) | API 요청 처리 순서와 익명 접근 제어, CSR로 사용자 만들기, RBAC |
| 03-02 | [03-02.파드 권한과 클러스터 업그레이드 — ServiceAccount·kubeadm](./03-02.%ED%8C%8C%EB%93%9C%20%EA%B6%8C%ED%95%9C%EA%B3%BC%20%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0%20%EC%97%85%EA%B7%B8%EB%A0%88%EC%9D%B4%EB%93%9C%20%E2%80%94%20ServiceAccount%C2%B7kubeadm.md) | ServiceAccount 최소 권한·토큰 발급/폐기, 버전 체계와 kubeadm 업그레이드 |
| 04-01 | [04-01.노드 호스트 굳히기 — 패키지·계정·포트·AppArmor·seccomp](./04-01.%EB%85%B8%EB%93%9C%20%ED%98%B8%EC%8A%A4%ED%8A%B8%20%EA%B5%B3%ED%9E%88%EA%B8%B0%20%E2%80%94%20%ED%8C%A8%ED%82%A4%EC%A7%80%C2%B7%EA%B3%84%EC%A0%95%C2%B7%ED%8F%AC%ED%8A%B8%C2%B7AppArmor%C2%B7seccomp.md) | 호스트 OS 줄이기, 계정과 파일 권한, 외부 네트워크 줄이기, AppArmor·seccomp |
| 05-01 | [05-01.파드 보안 설정 강제하기 — securityContext·Pod Security Admission·Gatekeeper](./05-01.%ED%8C%8C%EB%93%9C%20%EB%B3%B4%EC%95%88%20%EC%84%A4%EC%A0%95%20%EA%B0%95%EC%A0%9C%ED%95%98%EA%B8%B0%20%E2%80%94%20securityContext%C2%B7Pod%20Security%20Admission%C2%B7Gatekeeper.md) | securityContext, Pod Security Admission, OPA Gatekeeper |
| 05-02 | [05-02.데이터와 실행 경계 지키기 — etcd 암호화·런타임 샌드박스·mTLS](./05-02.%EB%8D%B0%EC%9D%B4%ED%84%B0%EC%99%80%20%EC%8B%A4%ED%96%89%20%EA%B2%BD%EA%B3%84%20%EC%A7%80%ED%82%A4%EA%B8%B0%20%E2%80%94%20etcd%20%EC%95%94%ED%98%B8%ED%99%94%C2%B7%EB%9F%B0%ED%83%80%EC%9E%84%20%EC%83%8C%EB%93%9C%EB%B0%95%EC%8A%A4%C2%B7mTLS.md) | etcd 암호화, RuntimeClass 샌드박스(gVisor·Kata), mTLS |
| 06-01 | [06-01.이미지 작게 만들고 미리 검사하기 — 베이스 이미지·멀티 스테이지·Hadolint·Kubesec](./06-01.%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EC%9E%91%EA%B2%8C%20%EB%A7%8C%EB%93%A4%EA%B3%A0%20%EB%AF%B8%EB%A6%AC%20%EA%B2%80%EC%82%AC%ED%95%98%EA%B8%B0%20%E2%80%94%20%EB%B2%A0%EC%9D%B4%EC%8A%A4%20%EC%9D%B4%EB%AF%B8%EC%A7%80%C2%B7%EB%A9%80%ED%8B%B0%20%EC%8A%A4%ED%85%8C%EC%9D%B4%EC%A7%80%C2%B7Hadolint%C2%B7Kubesec.md) | 작은 베이스 이미지, 멀티 스테이지 빌드, Hadolint·Kubesec 검사 |
| 06-02 | [06-02.믿을 수 있는 이미지만 들이기 — 서명·digest·레지스트리 허용 목록·Trivy](./06-02.%EB%AF%BF%EC%9D%84%20%EC%88%98%20%EC%9E%88%EB%8A%94%20%EC%9D%B4%EB%AF%B8%EC%A7%80%EB%A7%8C%20%EB%93%A4%EC%9D%B4%EA%B8%B0%20%E2%80%94%20%EC%84%9C%EB%AA%85%C2%B7digest%C2%B7%EB%A0%88%EC%A7%80%EC%8A%A4%ED%8A%B8%EB%A6%AC%20%ED%97%88%EC%9A%A9%20%EB%AA%A9%EB%A1%9D%C2%B7Trivy.md) | 이미지 서명과 digest, 허용 레지스트리(ImagePolicyWebhook), Trivy 스캔 |
| 07-01 | [07-01.실행 중인 클러스터 지켜보기 — Falco·불변 컨테이너·감사 로그](./07-01.%EC%8B%A4%ED%96%89%20%EC%A4%91%EC%9D%B8%20%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0%20%EC%A7%80%EC%BC%9C%EB%B3%B4%EA%B8%B0%20%E2%80%94%20Falco%C2%B7%EB%B6%88%EB%B3%80%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%C2%B7%EA%B0%90%EC%82%AC%20%EB%A1%9C%EA%B7%B8.md) | Falco 규칙, 불변 컨테이너, audit policy |

2·3·5·6장은 두 편으로 나눴습니다. 6장은 원문 순서 대신 이미지를 만드는 쪽(06-01)과 들이는 쪽(06-02)으로 나눴습니다. 부록은 별도 편이 없습니다. 답은 2~7장의 각 편 「정답」 절에 들어 있으며, 2장 연습 4·5는 Kubernetes Dashboard 보관(archived)으로 02-02에서 제외했습니다.

편 나눔의 근거가 된 장별 단어 수는 `pdftotext`로 쟀습니다. 1장 2,453, 2장 8,002, 3장 5,718, 4장 5,600, 5장 8,460, 6장 7,431, 7장 5,880, 부록 5,409단어입니다.



## 장과 시험 도메인

책의 장 순서가 시험 도메인 순서를 따르므로, 도메인 하나가 장 하나에 대응합니다. 비중은 CNCF CKS 커리큘럼 v1.37 기준이며 2026-11-27에 조회했습니다.

| 장 | 책의 주제 | 시험 도메인 | 비중 |
|----|----------|------------|-----:|
| 1 | 자격증 경로와 시험 안내 | — | — |
| 2 | 클러스터 설정 | Cluster Setup | 15% |
| 3 | 클러스터 하드닝 | Cluster Hardening | 15% |
| 4 | 노드 호스트 하드닝 | System Hardening | 10% |
| 5 | 마이크로서비스 취약점 줄이기 | Minimize Microservice Vulnerabilities | 20% |
| 6 | 공급망 보안 | Supply Chain Security | 20% |
| 7 | 모니터링·로깅·런타임 보안 | Monitoring, Logging and Runtime Security | 20% |



## 위임 대상

이 책과 겹치는 주제는 형제 책 노트에 맡기고 링크만 겁니다. 『Container Security』는 커널이 세우는 격리 경계를, 『Kubernetes in Action』은 오브젝트를 다루므로 이 책과 층이 다릅니다.

- 샌드박싱(seccomp·AppArmor·gVisor·Kata): [컨테이너 격리 강화](../container-security/08-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EA%B2%A9%EB%A6%AC%20%EA%B0%95%ED%99%94%20%E2%80%94%20%EC%83%8C%EB%93%9C%EB%B0%95%EC%8B%B1%EC%9D%98%20%EC%84%B8%20%EA%B0%88%EB%9E%98.md), [컨테이너 격리 깨뜨리기](../container-security/09-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EA%B2%A9%EB%A6%AC%20%EA%B9%A8%EB%9C%A8%EB%A6%AC%EA%B8%B0%20%E2%80%94%20%EC%84%A4%EC%A0%95%20%ED%95%98%EB%82%98%EB%A1%9C%20%EB%AC%B4%EB%84%88%EC%A7%80%EB%8A%94%20%EA%B2%BD%EA%B3%84.md)
- 이미지 공급망: [이미지 공급망 보안](../container-security/06-02.%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EA%B3%B5%EA%B8%89%EB%A7%9D%20%EB%B3%B4%EC%95%88%20%E2%80%94%20%EB%B9%8C%EB%93%9C%EB%B6%80%ED%84%B0%20%EB%B0%B0%ED%8F%AC%EA%B9%8C%EC%A7%80.md)
- 런타임 탐지: [컨테이너 런타임 보호](../container-security/13-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EB%9F%B0%ED%83%80%EC%9E%84%20%EB%B3%B4%ED%98%B8%20%E2%80%94%20%EC%A0%95%EC%83%81%EC%9D%84%20%EC%A0%95%EC%9D%98%ED%95%B4%20%EC%9D%B4%EC%83%81%EC%9D%84%20%EC%9E%A1%EB%8B%A4.md)
- NetworkPolicy 일반 동작: [NetworkPolicy와 DNS](../networking-and-kubernetes/04-03.NetworkPolicy%EC%99%80%20DNS.md)
- RBAC 설계와 운영: [RBAC 노트](../kubernetes-up-and-running/14-01.RBAC%20%E2%80%94%20%EC%9D%B8%EA%B0%80%EB%A5%BC%20%EC%84%A4%EA%B3%84%ED%95%98%EA%B3%A0%20%EC%9A%B4%EC%98%81%ED%95%98%EB%8A%94%20%EB%B2%95.md)
- 어드미션 정책(Gatekeeper): [Policy and Governance](../kubernetes-up-and-running/20-01.Policy%20and%20Governance%20%E2%80%94%20Gatekeeper%20%EB%A1%9C%20%EB%A7%8C%EB%93%A4%EA%B8%B0%20%EC%A0%84%EC%97%90%20%EB%A7%89%EA%B3%A0%20%EB%A7%8C%EB%93%A0%20%EB%92%A4%EC%97%90%20%EC%84%B8%EB%8A%94%20%EB%B2%95.md)



## 로드맵 속 자리

[쿠버네티스 로드맵](../../k8s-keywords.md)의 6단계 「보안과 확장」 개념 표는 API 접근 하드닝(3장)과 감사 로그(7장) 행을 이 책으로 잇습니다. 두 행은 형제 책 노트가 없어서 책 칸이 이 책을 가리킵니다.



## 장별 메모

- 버전: 책은 쿠버네티스 1.26 기준입니다. 보안 기본값과 필드는 버전마다 바뀌므로, 노트에는 현재 값을 버전과 함께 적습니다.
- 번호와 도식: 파일명은 `NN-MM.제목.md`입니다. 도식은 `_assets/`의 SVG이고 생성 스크립트는 `_assets/_gen/`에 있습니다.
- 작성 규약: `writing-method` 스킬의 정독 노트 규약을 따릅니다.
- Spring 절: 접점이 자연스러운 5장(Secret 소비)과 7장(컨테이너 불변성)만 후보입니다. 지금 노트에는 없습니다.



## 학습 상태

> 세션을 새로 열 때 이 표부터 읽습니다.

| 항목 | 현재 값 |
|------|--------|
| 진행률 | 7/7 장, 정독 노트 11편. 부록 답은 각 편의 「정답」 절에 있음(2장 연습 4·5는 Dashboard 보관으로 02-02에서 제외) |
| 난이도 레벨 | 입문 (2027-01-02 03-02 앞 편 지연 검증 2문항 중 2부분 막힘[직전 `[고확신 오답]` 2건 교정]으로 입문 유지; 2026-12-30 03-02 앞 편 지연 검증 2문항 중 2막힘[고확신 오답 포함]으로 입문 유지; 2026-12-28 02-02 지연 검증 1막힘 유지; 2026-12-24 02-01 지연 검증 2막힘으로 기본→입문 하향) |
| 막힌 지점 | 03-02 앞 편 지연 검증 완료(2027-01-01~02, 하루 넘긴 첫머리 지연 검증 2문항 중 2부분 막힘, ZPD 입문 유지 — 직전 `[고확신 오답]` 2건 모두 최초 독립 응답에서 교정 통과): [문항 1 · §1 `--bound-object-*` 없는 단기 토큰 즉시 무효화·SA UID 교체·10초 성공 캐시] 최초 독립 응답='`--bound-object-*` 없이 발급하면 `ServiceAccount` 를 직접 삭제해야 무효화됨(직전 `[고확신 오답]` 교정 통과)·1초 내 차단 불가 이유를 10초나 1분 지연으로 언급(10초 대 60초 미분리, 개별 폐기 API 부재·SA UID 원리·10초 성공 캐시 이유 누락)' · 도움 여부=되묻기 1회로 `ServiceAccount` 삭제·재생성 시 UID 변경 원리 자가 도출("해시값" 소폭 표현 오차 정정)·되묻기 2회로 10초 구분 도달(`?`, 불확실 어조), 단 개별 폐기 API 부재와 `TokenSuccessCacheTTL` 10초 성공 캐시 원리는 정답 공개(부분 막힘 2/5) · 시점/근거=2027-01-01 하루 넘긴 앞 편 지연 검증 1/2 · 설명 방식/효과=단계별 좌우 화살표 흐름 도식(SA UID 대조·10초 성공 캐시 만료) 설명, 학습자 소리 내 복기 확인 `도움됨` / [문항 2 · §1 투사 볼륨 1년 연장 호환성·파드 삭제 최대 60초 유예] 최초 독립 응답='투사 볼륨 요청 수명이 1시간이어도 설정값으로 1년 동안 유지될 수 있음(직전 `[고확신 오답]` 교정 통과)·`delete pod` 로 즉시 차단되지 않음(방향 통과); 단 1년 연장 이유(구형 클라이언트 호환성) 누락, 파드 삭제 지연을 "메모리에 값이 TTL로 남아 있어"로 10초 성공 캐시와 혼동(`?` 없음, 혼동 오개념) 및 파드 삭제 최대 60초 유예(`.metadata.deletionTimestamp`) 누락' · 도움 여부=되묻기 1회(1년 연장 이유)·되묻기 2회(파드 삭제 별도 시간) 모두 '정확히는 잘 모르겠습니다'로 미도달→정답 공개(부분 막힘 1~2/5) · 시점/근거=2027-01-02 하루 넘긴 앞 편 지연 검증 2/2 · 설명 방식/효과=단계별 좌우 화살표 흐름 도식(구형 클라이언트 호환성 1년 연장·파드 삭제 60초 유예 대 SA/Secret 10초 성공 캐시 분리) 설명(`모름`, 세션 종료 시점) / 오늘 막힌 축(2027-01-02): 03-02 §1 자동 마운트 투사 토큰 1년 연장 이유(파일 갱신을 다시 읽지 않는 구형 클라이언트 호환성, `--service-account-extend-token-expiration=true`) · §1 파드 삭제 최대 60초 유예(`.metadata.deletionTimestamp`) 대 `kube-apiserver` 메모리 성공 캐시(`TokenSuccessCacheTTL` 기본 10초, SA·Secret 삭제 시 지연) 구분 · §1 단기 토큰 개별 폐기(블랙리스트) API 부재 · §2 `kubeadm upgrade apply` 시 `ClusterConfiguration` 정적 파드 매니페스트 덮어쓰기(미검증 잔여) / 이하 2026-12-30 기록 — 03-02 Phase 1·2·4 완료(2026-12-29~30, 이견 없음, Phase 3 미실행[사용자 선택: ch03 Phase 4 후 실습 트랙 진행]): [Phase 4 · 세션 끝 상황형 1문항 중 1막힘(부분 통과) — 틀린 주장 반박(자동 마운트 투사 토큰 유출 대응 팀원 A·B 반박 및 유예 시간)] 최초 독립 응답='팀원 A 새 토큰 덮어쓰기 불가 반박 통과·팀원 B 파드 투사 토큰은 파드 UID 종속이라 해당 파드 삭제 시 Deployment 새 파드 생성돼도 옛 토큰 부활 불가 반박 통과; 단 팀원 A 의 1시간 뒤 자동 만료 주장을 맞다고 수긍(`?` 없음, `[고확신 오답]`) 및 파드 삭제 뒤 최대 60초 유예 시간 누락' · 도움 여부=1단계 원문 인용 힌트(`--service-account-extend-token-expiration` 기본값 `true`) 뒤 최대 1년 연장 자가 도출, 파드 삭제 60초 유예는 설명 요청으로 공개(부분 막힘 1, 최초 독립 응답 기준 유지; 당일 1문항이라 `level`·`last_verified`·`blocked_count` 미변경) · 시점/근거=2026-12-30 세션 끝 당일 Phase 4 1문항 · 설명 방식/효과=원문 1단계 인용 힌트 + 파드 삭제 60초 유예 vs Secret/SA 10초 캐시 구분 설명, 학습자 발언("SA 삭제 60초, 외부 Secret 10초" 소폭 혼동 정정 후 "투사 볼륨이었는데 이번에 하면서 좀 자신이 있어진 것 같다") 확인 `도움됨` · 마무리 질문(가장 자신 없는 부분)=투사 볼륨(자동 마운트·1년 연장·유예 시간 — 이번 세션으로 자신감 회복 중) / 오늘 막힌 축(2026-12-30): 03-02 §1 투사 볼륨 1년 연장 호환성(`--service-account-extend-token-expiration=true`, Phase 4 `[고확신 오답]`·지연 검증 1/2 막힘) 및 파드 삭제 60초 유예 대 `TokenSuccessCacheTTL` 10초 캐시 구분(Phase 4 누락·혼동) · §1 단기 토큰 즉시 무효화(`ServiceAccount` 는 UID 를 가진 클러스터 오브젝트라 삭제·재생성으로 무효화, 지연 검증 2/2 "토큰 자체 삭제" `[고확신 오답]`) · §2 `kubeadm upgrade apply` 시 `ClusterConfiguration` 정적 파드 매니페스트 덮어쓰기(Phase 2 보충) · 03-01 미검증 축(익명 접근 좁히기·CSR 발급 세부 설정) / 03-02 앞 편 지연 검증 완료(2026-12-30, 하루 넘긴 첫머리 지연 검증 2문항 중 2막힘, ZPD 입문 유지): [문항 1 · §1 투사 볼륨 자동 마운트 해제·`ca.crt`/`kube-root-ca.crt`·`true` 위험] 최초 독립 응답='자동 마운트 볼륨에 토큰·인증서 묶여 있어 `false` 시 인증서 누락으로 TLS 실패·ConfigMap 으로 인증서 별도 마운트·`-k` 검증 생략 비추천(핵심 원인·해결·`-k` 통과); 단 `automountServiceAccountToken: true` 의 보안 위험(최대 1년 연장 토큰 상시 노출·API 발견/노출 면적)과 세 번째 파일 `namespace` 누락("잘 기억이 안 나네요", 불확실 어조, 고확신 오답 아님)' · 도움 여부=되묻기 1회 뒤 '정확히는 모르겠네'·시퀀스 흐름 설명 요청→정답 공개(부분 막힘, 3/5 중 `true` 위험 축 미도달) · 시점/근거=2026-12-30 하루 넘긴 앞 편 지연 검증 · 설명 방식/효과=시퀀스 흐름 비교 도식(`true` 3파일·1년 연장 vs `false`+`kube-root-ca.crt`) 설명, 학습자 발언(RBAC 범위·기본값 `true`·Istio 연결 질문) 확인 `도움됨` / [문항 2 · §1 단기 토큰 유출 무효화·SA 삭제·재생성·폭발 반경·`--bound-object-*`] 최초 독립 응답='예방 방법(빈 `Secret` 에 `--bound-object-*` 묶어 유출 시 Secret 만 삭제) 통과; 단 즉시 무효화 대상을 "토큰 자체 삭제"로 오답(`?` 없음, `[고확신 오답]`) 및 영향 범위를 "외부 API 접속 불가"로 두 파드 구분 누락' · 도움 여부=되묻기 1회에서 `billing-watcher`(API 서버 먹통) 대 `billing-api`(HTTP·DB 멀쩡) 구분은 자가 도출했으나 즉시 무효화 대상은 되묻기 2회에서도 '토큰 자체 삭제·SA 가 오브젝트인지' 미도달→정답 공개(1/5 막힘, `[고확신 오답]`) · 시점/근거=2026-12-30 하루 넘긴 앞 편 지연 검증 · 설명 방식/효과=JWT 클레임 구조 및 `ServiceAccount` 오브젝트 삭제·재생성 UID 변경 흐름 설명(`모름`, 다음 턴 확인) / 이하 2026-12-29~30 기록 — 03-02 Phase 1·2 기록(이견 없음): [문항 1 · §1 투사 볼륨과 토큰 자동 마운트 끄기] 원인='토큰 자동 마운트·kubeadm join 토큰 혼동, HTTPS 에 개인 키 없이 단순 토큰만으로 가능한지 모름 / 2차도 왜 실패했는지 모름'(잘못 알던 인과 — mTLS 클라이언트 인증서와 단방향 TLS+Bearer 토큰 구분 및 자동 마운트 투사 볼륨에 ca.crt·namespace 가 함께 묶여 통째로 빠지는 구조 미도달; 1차 전제 보완 뒤 2차 '잘 모르겠다'·설명 요청으로 도움받음 닫힘; Phase 1 끝 새 장면 재확인 1/3에서도 `kubeconfig`·토큰 부재/다시 `true` 켜기로 답해 `ca.crt` 누락 및 `kube-root-ca.crt` ConfigMap 별도 마운트 미도달→도움받음 유지) / [문항 2 · §1 ServiceAccount 최소 권한(ClusterRole+RoleBinding)] 재개 결과 — 원인='RoleBinding 이 default 가 아닌 t23 네임스페이스에 매핑돼 403 발생'(일치) · 해결='ClusterRole + RoleBinding 조합으로 default 에 배치'(일치) · 비교=연속 곁질문 2회(`Role` 대 `ClusterRole` 재사용 차이·`RoleBinding` 대 `ClusterRoleBinding` 매핑 필드 구조)로 보류 닫힘 / [문항 3 · §1 토큰 수명과 폐기] 재개 결과 — 원인='새 토큰 발급 시 이전 토큰을 무효화하지 않고 새 토큰만 추가 발급돼 만료 시각(exp)까지 통과'(일치) · 해결/비교=연속 곁질문 2회(관리자 kubeconfig 대 default SA 기본 토큰 차이·기본 API 발견 범위)로 보류 닫힘; Phase 1 끝 새 장면 재확인 2/3에서 '모르겠네'(갱신 불가만 기억, SA 삭제·재생성 UID 변경·폭발 반경·`--bound-object-*` 미도달)→도움받음 닫힘 / [문항 4 · §2 버전 체계와 kubeadm 업그레이드 순서] 원인='API 서버가 중앙 게이트웨이라 버전이 다르면 소통 불가'(잘못 알던 인과 — 중앙 관문·호환성 깨짐은 일치하나 양방향 대칭으로 오해, 1차 반례에 '정확히는 모르겠다'→Spring 서버 v2/앱 v1 하위 호환 전제 제공 뒤 방향성(신규 API 요청 vs 하위 호환) 자가 도출) · 해결='kube-apiserver → 마스터 스케줄러·컨트롤러 → kubelet 순서'(일치) · 비교='자주 올리면 작업 부담 vs 미루면 GitLab 처럼 중간 버전 경유·수정 폭 증가'(일치, 보안 패치 EOL 보완) · 한 줄 설명 통과 / [문항 5 · §2 노드 drain 실패·지연 조건과 cordon 잔류] 원인='단독 파드는 지워지면 컨트롤러가 없어 다시 부활시킬 수 없기 때문에 drain 이 막음'(일치) · 해결(계속 진행)='단독 파드 YAML 백업 후 먼저 삭제하고 업그레이드 뒤 재생성'(일치) · 해결(취소 시 원복)='데몬셋 지시인가? → 단독 파드 지우고 다시 올리면 되는데 뭐가 문제인지 잘 모르겠네'(잘못 알던 인과/몰랐던 사실 — drain 1단계 선행 cordon 이 2단계 축출 실패 뒤에도 SchedulingDisabled 로 남아 uncordon 필요함 미도달, 2차 '잘 모르겠네'로 설명 후 도움받음 닫힘; 비교는 설명 정리; 2026-12-30 Phase 1 끝 재확인 3/3(`emptyDir` `drain` 실패 후 취소 시 `cordon` 잔류 → `kubectl uncordon` 원복)에서 최초 독립 응답 통과!) / 설명 방식/효과=단계별 화살표 흐름 도식·Spring 비유(단방향 TLS+Bearer 대 mTLS, 은행 즉석 퀴즈 숫자 난수/SHA-256 서명, JWT 생명줄 UID 3종 비교) → 학습자 발언("설명은 위에처럼 흐름이 보이게 해 줘야 합니다"·"이해했습니다") 확인 `도움됨` / 보강 후보(03-02): 1. `## 1. ServiceAccount 권한 › ### 투사 볼륨으로 들어오는 토큰` — 03-01 사람 사용자(mTLS 클라이언트 인증서+개인 키) 대 파드(단방향 TLS 서버 검증 `ca.crt` + HTTP `Authorization: Bearer` JWT) 인증 방식·층 분리 차이 미기재(+ TLS 핸드셰이크 세부 원리는 형제 노트 링크 위임) · 2. `## 1. ServiceAccount 권한 › ### 토큰 폐기와 무효화 제약` — 발급 방식 3종(옵션 없는 `create token` SA UID 단일 vs `--bound-object-*` Secret UID vs 투사 토큰 Pod UID)의 JWT 생명줄 대조 구조와 SA 삭제·재생성 폭발 반경이 일반 앱·Deployment 가 아닌 `kube-apiserver` 호출 파드에 한정됨을 짧은 비교 표/흐름으로 보강 / 오늘 막힌 축(2026-12-29): 03-02 §1 투사 볼륨과 자동 마운트 끄기(mTLS 대 단방향 TLS+Bearer 층 분리·`automountServiceAccountToken: false` 시 `ca.crt` 누락·`kube-root-ca.crt` ConfigMap 별도 마운트, Phase 1·재확인 1/3 도움받음) · §1 토큰 수명과 무효화 제약(자동 마운트 1년 연장 호환성·SA 삭제·재생성 UID 변경 및 API 호출 파드 폭발 반경·`--bound-object-*` Secret/파드 UID 생명줄·10초 성공 캐시·60초 유예, Phase 1 보류·재확인 2/3 도움받음) · §2 노드 `drain` 실패 후 취소 시 `cordon` 잔류와 `uncordon` 원복(Phase 1 도움받음·재확인 3/3 이월) · §2 버전 스큐 방향성(하위 호환 비대칭, 1차 잘못 알던 인과→자가 도출 통과) · §1 `ClusterRole`+`RoleBinding` 대 `ClusterRoleBinding`/`Role` 비교(비교 보류) / 03-01 Phase 1·2·4 완료(2026-12-28~29, 이견 없음, Phase 3 미실행[사용자 선택]): [Phase 4 · 세션 끝 상황형 1문항 중 0막힘 — 틀린 주장 반박(`kubectl exec` 연결 요청 3관문 어드미션 적용)] 최초 독립 응답='`create`/`update` 쓰기 요청뿐 아니라 `exec` 같은 연결 요청도 3관문 어드미션 거침, `pods/exec` RBAC 있고 403 아니므로 인증·인가 통과 후 3관문 보안 정책 검증 거절'(확신 있음, `?` 없음) · 도움 여부=최초 독립 응답(통과) · 시점/근거=2026-12-29 세션 끝 당일 Phase 4 1문항(당일 1문항이라 `level`·`last_verified`·`blocked_count` 미변경) · 마무리 질문(가장 자신 없는 부분)=익명 접근 좁히기와 CSR·CRT 발급 흐름의 세부 설정 / Phase 1 기록 — [문항 1 · §1 API 요청 세 관문(인증·인가·어드미션)] 원인='정확히 모르겠다'(몰랐던 사실 — Java/Spring 세 관문 전제 제공 뒤 2차 '잘 모르겠다'·파이프라인 흐름 요청으로 `도움받음` 닫힘, 2026-12-29 새 장면 재확인 1/3에서도 기억 안 남→재설명 후 `도움받음` 유지, Phase 4에서 전이 통과) / [문항 2 · §1 익명 접근 끄기와 좁히기] 원인='헬스체크가 익명으로 접근해서 막힘, 주체는 컨트롤러/스케줄러'(잘못 알던 인과 — 익명 헬스체크 차단은 일치하나 주체를 컨트롤러·스케줄러로 봄, 반례 질문 뒤 `kubelet` 자가 교정) · 해결='`kubelet` 아닌 경우 차단 → 로컬 IP 빼고 차단 → 모르겠다'(잘못 알던 인과 — 자격 증명 없는 probe라 주체 식별 불가·6443 공용 입구 반례 뒤 '모르겠다'로 `도움받음` 닫힘; 2026-12-29 새 장면 재확인 2/3에서 `cluster-info` 차단 원인·`--discovery-file` 대체 방식 혼자 도출 통과) / [문항 3 · §2 사람 사용자 인증서(CSR·개인 키·OIDC)] 원인='인증서는 CA 서명 공개키 문서·개인 키 필요, CSR은 서명해 준 곳의 공개키'(잘못 알던 인과 — 인증서 역할과 개인 키 필요는 일치하나 CSR을 CA 공개키로 오해·흐름도 요청으로 설명 제공) · 해결/비교=연속 곁질문 2회(인증서 내용·전자서명 방향·CSR/CRT 제출처 혼동)로 `보류` 닫힘 → 2026-12-29 새 장면 재확인 3/3에서 `.csr`(CA 제출)·`.key`(로컬 보관)·`.crt`(API 접속 신분증) 3종 전부 즉시 정확 답변 통과 / [문항 4 · §2 그룹 Role·RoleBinding과 `can-i --as-group`] 원인='잘 모르겠다'(몰랐던 사실 — `User` DB 부재 전제 1개 제공 뒤 인증서 미제출로 그룹 모름 자가 도출) · 해결='인증서를 같이 넘겨야 함'(잘못 알던 인과 — 개인 키 로컬 보관으로 관리자 대리 접속 불가 보완 뒤 `--as-group` 정리) · 비교='그룹 지정이 RoleBinding 강제 여부로 혼동'(잘못 알던 인과 — 10명 입사·퇴사 조건 질문 뒤 그룹 단위 관리 편의 대 인증서 `O` 고정·개별 폐기 불가 자가 도출, 통과) / 보강 후보(03-01): 1. `## 1. API 요청 처리와 접속 경로`(`03-01.request-stages.svg`) — 기존 도식에 `kube-apiserver` 프로세스 경계(앞단 방화벽·L4 LB 구분)와 클라이언트 인증서 경로 표기 보강 · 2. `## 1. … › ### 익명 접근 끄기와 좁히기` — `kubeadm join --discovery-token`(`cluster-info` 401 실패) 대 `--discovery-file` 대체 합류 흐름도 도식 추가 · 3. `## 1. … › ### 파드와 클라이언트의 접속 경로` — 보안 포트(`--secure-port` 6443) 의미(과거 비보안 포트 구분, `kubernetes` Service 443→6443 L4 포워딩) 보강 · 4. `## 2. … › ### 인증서 발급`(`03-01.csr-user-flow.svg`) — CA 서명·TLS 핸드셰이크 개인 키 소유 증명 도식 상세화, heredoc 없는 순수 CSR YAML 원본 예시, 관리자 CSR 검토(`get csr`·`describe`·`openssl req -noout -text`)·승인/거부(`approve`/`deny`) 및 `kube-controller-manager` 비동기 서명(`Pending → Approved,Issued`) 절차 추가(메인 브리프 전달 대상) / 오늘 막힌 축(2026-12-29): 03-01 §1 익명 접근 좁히기 세부 설정(`kubelet` probe `/livez`·`/readyz`·`/healthz`, `AuthenticationConfiguration` `anonymous.conditions`·`--anonymous-auth` 상호 배타·백업 위치·`cluster-info`/`--discovery-file`·`kubeadm upgrade` 덮어쓰기, Phase 1 잘못 알던 인과·도움받음 + 자신 없음) · §2 CSR·CRT 발급 흐름 세부 설정(개인 키 로컬 유지·CSR CA 제출·`signerName`/`usages`/`expirationSeconds`·승인 뒤 1시간 삭제·`O=system:masters` 거부·개별 폐기 불가 대 OIDC, Phase 1 잘못 알던 인과·보류 + 자신 없음) · §1 API 요청 세 관문(인증 401→인가 403→읽기 건너뛰기/쓰기·연결 어드미션 Mutating·Validating, Phase 1·재확인 도움받음→Phase 4 통과) · §2 그룹 RoleBinding과 `User` DB 부재(`--as-group` 필요성·`secrets` `get`/`list`/`watch` 축소, Phase 1 잘못 알던 인과) / 02-02 앞 편 지연 검증 완료(2026-12-28, 하루 넘긴 첫머리 지연 검증 2문항 중 1막힘, ZPD 입문 유지): [문항 1 · §1 메타데이터 덜 막히는 3조건] 최초 독립 응답='CNI NetworkPolicy 미지원·`hostNetwork`·다른 egress 허용 정책 3가지 모두 정확'(확신 있음, `?` 없음) · 도움 여부=최초 독립 응답(5/5 통과) · 시점/근거=2026-12-28 하루 넘긴 앞 편 지연 검증 / [문항 2 · §1 Cilium 기본 `ipBlock`+`namespaceSelector: {}` 별도 `- to:` OR 배치 및 빈 `{}` 의미] 최초 독립 응답='`ipBlock`에 파드 IP 미포함·`namespaceSelector` 필요·`OR` 결합 방향만 언급'(불확실 어조, 고확신 오답 아님; YAML 별도 원소 분리·동일 원소 API 거부·빈 `{}`=모든 네임스페이스 파드라 메타데이터 서버 미개방 누락) · 도움 여부=되묻기 1회 뒤 설명 요청→정답 공개(1/5 막힘) · 시점/근거=2026-12-28 하루 넘긴 앞 편 지연 검증 · 설명 방식/효과=Java/Spring 허용 규칙 리스트 비유+YAML 비교 코드 설명, 학습자 발언("네임스페이스 셀렉터는 내부만 통신하기 때문에 169.254.169.254가 허용되는 경우는 없다는 거지? 외부와 내부 통신에 대한 차이") 확인 `도움됨` / 이하 2026-12-24 기록 — 02-02 Phase 1·2·4 완료(2026-12-24, 이견 없음, Phase 3 미실행[사용자 선택]): [Phase 4 · 세션 끝 상황형 1문항 중 1막힘 — 설정 오류 진단(Cilium 기본 `ipBlock`+`namespaceSelector: {}` 동일 원소 오류)] 최초 독립 응답='`ipBlock`을 쓰지 않거나 Cilium 설정에서 파드·노드 IP 허용 옵션을 켜야 할 것 같고 그 외 잘 모르겠다'(불확실 어조, 고확신 오답 아님; YAML 동일 원소 오류·별도 OR 분리 미도달) · 도움 여부=원문 1줄 힌트(`ipBlock`은 다른 셀렉터와 한 원소에 함께 적을 수 없어 API 서버 거부) 제공 뒤에도 '잘 모르겠다'로 미도달→정답 공개 · 시점/근거=2026-12-24 세션 끝 당일 Phase 4 1문항(당일 1문항이라 `level`·`last_verified`·`blocked_count` 미변경) · 설명 방식/효과=수정 YAML 및 `egress` 허용 목록·`namespaceSelector: {}` 빈 중괄호(모든 네임스페이스) 의미 설명, 학습자 발언("모든 네임스페이스를 선택하기 때문에 모두 허용이 돼 버린다. 이해했습니다") 확인 `도움됨` · 마무리 질문(가장 자신 없는 부분)=연속 곁질문으로 보류 / Phase 1 기록 — [문항 1 · §1 노드 기본 포트와 방화벽] 원인='kubectl은 6443→8443 변경인데 기본 포트만 열어 막힘(일치), 노드 간 파드 통신은 기본 포트 외 앱 서비스 포트들이 호스트 방화벽에 막혀 실패'(잘못 알던 인과 — 파드 트래픽이 앱 서비스 포트 그대로 호스트 방화벽을 통과한다고 봄; CNI 노드 간 포트 전제 보완 뒤 정리) · 해결='Used By: Self·etcd 방화벽 범위 정확히 모르겠다'(몰랐던 사실 — 전제 1개 제공 뒤 Self 로컬 전용·etcd 컨트롤 플레인 내부 허용 도출) · 비교='공용 인터넷 편의성·노출면 vs VPN 보안·접속 제약'(일치) · 한 줄 설명 통과 / [문항 2 · §1 메타데이터 서버로 가는 egress 차단] 원인='NetworkPolicy 없어서 + CNI 노드 간 포트를 열어 줘서 뚫림'(잘못 알던 인과 — NetworkPolicy 부재는 일치하나 인바운드/노드 간 CNI 개방과 파드→VM 로컬 메타데이터 egress 방향을 혼동; 단일 노드 반례·흐름 도식 뒤 층 분리 정리) · 해결='Egress 정책 걸면 기본 차단이므로 169.254.169.254만 막고 나머지는 허용으로 풀어야 함'(일치 — 선택·잠금 원리와 ipBlock 전체 허용+단일 IP 제외 구조 도출) · 비교='문항 3 비교로 통합 진행' / [문항 3 · §1 정책이 덜 막거나 더 막는 조건(누수·합집합)] 원인='두 정책이 OR 합집합으로 적용돼 기본 거부 위에 하나 빼고 전체 허용이 겹쳐 외부 IPv4 전체가 열림'(일치 — 02-01 막힌 축 OR 합집합 자가 적용 성공) · 해결='다른 egress 정책이 뚫을 수 있음 + Ingress 전용 정책이 Egress를 전체 허용으로 덮는지 혼동, CNI·hostNetwork 미언급'(잘못 알던 인과 — Ingress/Egress 독립 정리 및 hostNetwork 용어 제공 뒤 veth 우회 추론) · 비교='OR 혼합 주의 일치, 단 화이트리스트=공개망·블랙리스트=폐쇄망으로 정반대 혼동'(잘못 알던 인과 — 폐쇄망 반례 뒤 자가 교정) · 한 줄 설명='OR 합집합·화이트/블랙리스트 통과, 메타데이터 덜 막히는 3조건 재확인(새 장면)에서 다른 egress 정책만 회상하고 CNI 미지원·hostNetwork 미도달(도움받음)' / [문항 4 · §1 정책이 덜 막거나 더 막는 조건(Cilium·IPv6 오차단)] 원인='IPv4만 선언해 IPv6 선언이 없어 차단됨(IPv6 일치, Cilium 기본 ipBlock 내부 미매칭은 초기 도움받음→Phase 1 끝 새 장면 재확인에서 원인 혼자 도출 통과)' · 해결='IPv6 허용 방법 물어봄(몰랐던 사실 — ::/0·별도 원소 OR 전제 제공 뒤 외부=ipBlock·내부=라벨 셀렉터 도출, 단 Phase 1 끝 재확인에서 namespaceSelector: {}·별도 - to: 수정 방식 미도달로 도움받음)' · 비교='블랙리스트/화이트리스트 같은 최소 권한 대 호환성 축'(일치) · 한 줄 설명 통과 / [문항 5 · §2 플랫폼 바이너리 체크섬 검증] 원인='FAILED·종료 코드 0 아님'(일치) · 해결='오염·달라진 바이너리 재다운로드해 SHA-256 같을 때까지 확인'(일치) · 비교='체크섬은 파일 위조 확인, 서명 검증은 어디에 쓰는지 모름'(몰랐던 사실 — 전제 1개 제공 뒤 체크섬 동시 위조를 서명 검증이 잡는다는 핵심 도출, 체크섬=공개 키 혼동 정정) · 한 줄 설명 통과 / 보강 후보(02-02): 1. 노드 포트와 메타데이터 서버 보호 › 메타데이터 서버로 가는 egress 차단 — 표준 NetworkPolicy에 특정 IP를 직접 거부(deny)하는 필드가 없어 0.0.0.0/0 전체 허용 + except 제외 구조를 쓰는 이유 미기재 / 오늘 막힌 축(2026-12-24): 02-02 §1 정책이 덜 막거나 더 막는 조건(`ipBlock`+`namespaceSelector` 동일 원소 불가·별도 `- to:` OR 분리·`namespaceSelector: {}` 빈 중괄호 의미·API 서버 `CiliumNetworkPolicy` `kube-apiserver` entity·IPv6 `::/0` `except: fd00:ec2::254/128`, Phase 1·4 도움받음/막힘) · §1 메타데이터 덜 막히는 3조건(CNI 미지원·`hostNetwork`·다른 egress 허용 정책, 재확인 도움받음) · §1 노드 기본 포트와 방화벽(공식 표 누락 CNI 노드 간 포트 대 앱 서비스 포트, 잘못 알던 인과) · §1 호스트 인바운드 대 파드→메타데이터 egress 층 분리 및 화이트/블랙리스트 구분(잘못 알던 인과) · §2 체크섬(해시 지문) 대 `cosign` 서명 검증(같은 출처 동시 변조 방어) / 02-01 앞 편 지연 검증 완료(2026-12-24, 하루 넘긴 첫머리 지연 검증 2문항 중 2막힘, ZPD 기본→입문): [문항 1 · §2 WARN 분기] 최초 독립 응답='실행된 노드(모드)가 달라서'(불확실 어조 `?`, 오답) · 되묻기 1·2회='모르겠다/이해 못 함'(미도달→정답 공개, 1/5 막힘) · 설명 방식/효과=원문 표 기준(`tests`+`scored:false`→PASS vs `type:manual`→항상 WARN) 설명, 학습자 발언 확인 `도움됨` / [문항 2 · §3 TLS Ingress 443 인증서 오류] 최초 독립 응답='TLS에서 정상 Secret 보고 있는지·인증 제대로 되는지'(불확실 어조 `?`, Secret 참조 방향만 부분 언급; 네임스페이스·가짜 인증서·`SAN`·`hosts`/`rules`·`--cacert` 짝 누락) · 되묻기 1회='구체적으로 말하기 힘듦' · 되묻기 2회='Ingress 컨트롤러가 CA와 Secret을 읽는다'(역할 혼동 오개념, 미도달→정답 공개, 1/5 막힘) · 설명 방식/효과=서버(Secret) 대 클라이언트(`--cacert`) 역할 분리 및 3대 점검 지점 설명, 학습자 재진술 확인 `도움됨` / 이하 2026-12-23 기록 — 02-01 Phase 1·2 완료(2026-12-23, 이견 없음, Phase 3 미실행·Phase 4 미실시로 종료): [문항 1 · 1 닫기] 원인='기본 막는 정책 없어 노드·네임스페이스 간 모두 통신 가능'(일치) · 해결='backend→frontend Egress도 허용 + 두 정책 결합은 AND'(잘못 알던 인과 — 반례 질문 뒤 미선택 방향 비격리·정책 간 OR 합집합 자가 교정) · 비교='단일 파드 정책 vs 기본 거부+덧씌우기'(일치) · 한 줄 설명 통과 / [문항 2 · 1 닫기] 원인='대시 두 번으로 OR 결합'(일치) · 해결='대시 제거'(일치) · 비교='kubernetes.io/metadata.name을 상단 metadata.namespace로 혼동'(잘못 알던 인과 — YAML 자리 보완 뒤 1:1 정확 매칭 vs 그룹 라벨 정리) · 한 줄 설명 통과 / [문항 3 · 1 닫기] 원인='DNS 53번 차단'(일치) · 해결='CoreDNS 라벨로 좁힘'(일치) · 비교='블랙리스트 vs 화이트리스트'(일치) · 한 줄 설명 통과 / [문항 4 · 2 점검] 원인='Job이 뜬 노드만 검사·마스터 테인트로 워커 배치'(일치) · 해결='kube-system 네임스페이스로 NoSchedule 테인트 우회'(잘못 알던 인과 — 전제 제공 뒤 tolerations 단독 시 워커 배치 가능성·노드별 실행 도출) · 비교='job.yaml 고정 vs job-master.yaml(:latest)'(보류→재확인 미답, 도움받음) / [문항 5 · 2 점검] 원인='정적 파드 kubelet 실시간 감시'(일치) · 해결(복구)='노드 로그 확인 후 매니페스트 수정'(일치) · 해결([WARN] 1.2.11 vs 1.2.20)='1·2차 모르겠다'(몰랐던 사실 — 재확인 미답, 도움받음) / [문항 6 · 3 입구 암호화] 원인='앞단 L7 프록시 TLS 종료 후 내부 HTTP'(일치) · 해결='Istio mTLS'(일치) · 비교='보안성 vs 파드별 인증서 관리'(일치) · 한 줄 요약 보류 / [문항 7 · 3 입구 암호화] 원인='443 표시 중 curl --cacert 검증 오류 1·2차 모르겠다'(몰랐던 사실 — 재확인에서 Ingress YAML만 짚고 Secret 이름·네임스페이스→가짜 인증서 및 인증서 SAN 누락·불일치 미도달, 도움받음) / 보강 후보: 1. NetworkPolicy 격리 › 셀렉터의 AND 와 OR — kubernetes.io/metadata.name을 from[].namespaceSelector.matchLabels에 넣는 짧은 YAML 예시 부재(상단 metadata.namespace와 자리 혼동 소지) / 보강 후보: 2. kube-bench 점검 › Job 실행과 배치 조건 — tolerations만으로는 워커 노드 배치를 못 막아 nodeAffinity를 함께 쓰는 이유와 operator: Exists(빈 값 라벨) 의미 미기재 / 오늘 막힌 축(2026-12-23): 02-01 §1 기본 거부와 허용의 합집합(미선택 방향 비격리·정책 간 OR 합집합) · §1 셀렉터의 AND 와 OR(from[].namespaceSelector의 kubernetes.io/metadata.name 자리 구분) · §2 Job 실행과 배치 조건(kube-system 아닌 tolerations+nodeAffinity 조합·노드별 점검·job-master.yaml :latest 비교) · §2 결과 판정과 Manual 항목(tests+scored:false→PASS vs type:manual→WARN, 도움받음) · §3 HTTPS 응답 확인/정답 6(Secret 이름·네임스페이스 불일치→가짜 인증서·SAN 누락·hosts/rules/--cacert 짝 검증, 도움받음) |
| 다음 레슨 후보 | 02·03장 Phase 3 실습 4묶음(순서 C→B→A→D, 처음부터 기존 GCP kubeadm 클러스터 w21 통일 — 사용자 결정, VM 추후 기동) 진행 + 03-02 잔여 막힘 축(1년 연장 구형 클라이언트 호환성 이유·파드 삭제 60초 유예 대 10초 성공 캐시·ClusterConfiguration 덮어쓰기) 실측 정착 (ZPD 입문 유지 — 2027-01-01~02 03-02 지연 검증 2문항 중 2부분 막힘, 직전 [고확신 오답] 2건 교정 통과) |
| 최근 검증 결과 | 02-01~07-01은 2026-11-05·11-06에 게이트 실패 0과 적대적 내용 검증을 마쳤습니다. 01-01은 2026-11-27에 공식 페이지 기준으로 다시 대조했습니다(KCSA 설명 수정, 도식 세 장 추가). 02-01·02-02·03-01·03-02는 2026-12-22에 보강했습니다(3장 03-01·03-02 분할 포함). 수정 곳 수는 git 이력에 있습니다 |
| 버전 차이 기록 | 4 (시험 기준 쿠버네티스 버전, Cluster Setup 비중, System Hardening 비중, Pod 보안 항목 표기) |
| 복습 회차 | 0 |

### 코칭 기록

- 2026-12-23 · 조언 · gate_overdue · lml ch06(21일 경과) · 학습자 답(답 없음)
- 2026-12-24 · 조언 · gate_overdue · lml ch06(22일 경과) · 학습자 답(답 없음)
- 2026-12-28 · 조언 · gate_overdue · lml ch06(26일 경과) · 학습자 답(답 없음)
- 2026-12-29 · 조언 · gate_overdue · lml ch06(27일 경과) · 학습자 답(답 없음)
- 2026-12-29 · 조언 · out_of_scope · 03-02 Phase 1 곁질문(TLS 난수·Jenkins 등)으로 문항 2건 보류 · 학습자 답(답 없음)
- 2026-12-30 · 조언 · gate_overdue · lml ch06(28일 경과) · 학습자 답(답 없음)
- 2027-01-02 · 조언 · gate_overdue · lml ch06(31일)·cks ch02(2일) · 학습자 답(답 없음)



## 관련 문서

- [『Container Security』 정독본](../container-security/README.md) — 같은 `book/` 영역, 격리 경계 중심의 짝
- [『Kubernetes in Action, 2판』 정독본](../kubernetes-in-action/README.md) — 오브젝트 중심의 짝, Secret·SecurityContext 사용법
- [『Kubernetes: Up and Running』 정독본](../kubernetes-up-and-running/README.md) — RBAC와 Gatekeeper 정책 운영
- [쿠버네티스 로드맵](../../k8s-keywords.md) — 6단계 보안 개념 표
- [08_cloud MOC](../../README.md) — 상위 카테고리 경계

[^author]: 저자 Benjamin Muschko가 쓴 『Certified Kubernetes Administrator (CKA) Study Guide』를 1장이 선행 학습 자료로 가리킵니다. 저자 서지와 출판일은 위 `source`의 서점 목록 페이지에서 확인했고, 출판사 O'Reilly의 제품 페이지는 접근이 막혀(HTTP 403) 직접 읽지 못했습니다.
