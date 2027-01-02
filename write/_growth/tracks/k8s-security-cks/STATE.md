---
topic: k8s-security-cks
scope: durable
level: 입문
last_verified: 2027-01-02
blocked_count: 2
next_lesson: "G1 Phase 3 실습 진입(cks-study-guide 02·03장 + security/01-02 투사 토큰·TokenReview 직접 확인) 및 다음 첫머리 security/01-02 막힌 축 재검증"
updated: 2027-01-02
---

# k8s-security-cks 학습 상태

## 미션 — 왜 이걸 배우는가
클러스터 경계·커널 격리(AppArmor·`seccomp`)·이미지 공급망·런타임 탐지를 근본 층위에서 설명·구성·진단한다. CNCF CKS 6개 도메인 실기 모의고사(Killer.sh·Killercoda)를 2시간 제한·공식 문서 참조 조건에서 합격선(67%) 이상으로 완주한다.

- **G1 (`2027-01-06`)**: 클러스터 설정·하드닝 — 진행 중 (`2026-12-30 ~ 2027-01-02` 개념 정본 4편 Phase 1·2, 3·4편 지연 검증 2문항 완료).
- **G2 (`2027-01-15`)**: 시스템 하드닝·마이크로서비스 취약점 최소화 — 대기.
- **G3 (`2027-01-24`)**: 공급망·런타임 보안·감사 로그 — 대기.
- **G4 (`2027-02-03`)**: 실전 모의고사·블라인드 드릴·구두 방어 — 대기.

세부 목표·일정·학습 자료와 완료 후기 정본은 [goal.md](goal.md) 에 둔다.

## 현재 난이도 레벨
입문 — 2027-01-02 4편(`security/01-02`) 지연 검증 2문항 중 2막힘(`blocked_count: 2`)으로 ZPD 내림 신호이나 최하단(`입문`) 유지. 선행 전제(토큰 발급 공통점·온라인/오프라인 검증 경로 구분)를 실습과 다음 첫머리에서 보완한다.

## 이해 근거
- 3편(`security/01-01`) 지연 검증에서 `ca.key` 대 `etcd/ca.key` 분리(문항 1)와 CI/CD `notAfter` 검증(문항 2 전반)을 독립 통과했다.
- 4편(`security/01-02`) 지연 검증 문항 1(2027-01-02)에서 kubelet 선제 갱신 전제를 환기하자(되묻기 2회) 앱 1회 캐싱·`subPath` inode 고정 두 원인을 자력 도출했다(최초 독립 미도달로 막힘 유지).
- TLS·PKI(`fullchain`·`privkey`·`kubelet` 10250 대 `6443`)와 볼륨 마운트(`subPath` 대 `..data` 링크)는 짧은 좌우 화살표 도식과 Spring/일상 비유를 함께 둘 때 이해가 가장 빨리 고정됐다.

## 막힌 지점
- **1편 · [networking/04-01](../../../08_cloud/docs/kubernetes/networking/04-01.NetworkPolicy%20트래픽%20분할과%20CNI%20강제.md)** (Phase 1·2 · 문항 1 일치 / 문항 2 잘못 알던 인과·`보류`): 표준 NP 전역 강제 차단 불가(NS·Deny 부재·OR) · 파드별 허용 선배포 · `ClusterNetworkPolicy` 3티어 평가 순서.
- **2편 · [networking/01-01](../../../08_cloud/docs/kubernetes/networking/01-01.Ingress%20TLS·Secret%20갱신.md)** (Phase 1·2 · 문항 1 원인 일치·비교 `보류` / 문항 2 `보류`): 루트→중간→리프(`fullchain.pem`)·`tls.key` 분리 · 폐쇄망 Root CA 배포 · 단방향 TLS 대 mTLS · `--dry-run=client | apply` · CA 교체 3단계.
- **3편 · [security/01-01](../../../08_cloud/docs/kubernetes/security/01-01.TLS·API%20접근%20보안.md)** (지연 검증 2문항 완료 · 문항 1 통과 / 문항 2 `notAfter` 통과·`10250` 부분 막힘): `kubelet` `10250` 서빙 인증서 수동 CSR 승인(`serverTLSBootstrap`·`SAN`·신청/승인 분리).
- **4편 · [security/01-02](../../../08_cloud/docs/kubernetes/security/01-02.ServiceAccount·워크로드%20신원·RBAC.md)** (2027-01-02 하루 넘긴 지연 검증 2문항 중 2막힘 · `[고확신 오답]` 없음):
  - 문항 1(장애 진단 · 커스텀 `aud` 1시간 `401`): 최초 응답은 3,600초 만료·갱신 추정(`?`)으로 kubelet 선제 갱신 전제·두 원인 누락 → 되묻기 2회(화살표 도식 `도움됨`)로 앱 1회 캐싱·`subPath` inode 고정 자력 도출(정리 비유 효과 `모름`).
  - 문항 2(틀린 주장 반박 · 파드 삭제 2분 뒤 `TokenReview` 대 `OIDC JWKS`): 최초 응답에서 토큰 B 를 외부 발급으로 추정(`?`)·흐름 설명 요청 → 동일 Bound 투사 토큰 발급 대 검증 경로(온라인 `TokenReview` `+60초` 거부 vs 오프라인 `OIDC JWKS` `exp` 까지 통과)를 화살표·비유로 설명(`도움받음` · 효과 `모름`).
- **오늘 막힌 축(2027-01-02)**: `security/01-02` — 동일 Bound 토큰 발급 대 검증 경로(`TokenReview` `+60초` 거부 vs `OIDC JWKS` `exp` 통과), 커스텀 `aud` 1시간 `401` 최초 인출, 미검증 잔여 축(클라우드 신원 제약·`secrets` `list`·`watch` 전체 `data` 노출) (`security/01-01`: `kubelet 10250` 수동 CSR 승인).

## 미해결 질문
- OIDC(OpenID Connect·JWKS) 프로토콜 자체(발급·클레임·키 회전·서명 검증)를 추후 어느 별도 트랙·세션으로 분리할 것인가?
- `kubelet` `10250` 수동 CSR 승인 실패(`SAN` 불일치·미승인) 신호를 실제 클러스터 실습에서 어떻게 판별·조치할 것인가?
- `ClusterNetworkPolicy` 3티어 환경에서 기본 거부 `NetworkPolicy` 와 DNS 53 예외가 의도대로 조합되는가?

## 다음 레슨 후보 + 고른 이유
- **1순위 — `k8s-security-cks` G1 Phase 3 실습 진입** (`cks-study-guide` 02·03장 미실행 실습 + `security/01-02` 투사 토큰·`TokenReview`·`secrets list` 확인): 막힌 토큰 갱신·온라인 검증 경계와 선행 전제를 실측으로 고정하고, 만료된 `cks ch02` 게이트 재확인과 G1(`2027-01-06`) 기준을 함께 채우기 위해서다.
- **2순위 — 다음 세션 첫머리 `security/01-02` 변형 2문항 재검증**: `TokenReview` 대 `OIDC JWKS` 검증 경로 구분과 미검증 잔여 축(클라우드 신원 제약·`secrets` `list`·`watch`)을 최초 독립 인출로 끌어올리기 위해서다.
- **관심 메모**: OIDC(OpenID Connect·JWKS) 프로토콜 별도 학습 희망.
- **참고**: 인증서·트랙 보강 브리프(3개 축)는 2027-01-01 커밋 `70a807dc27` 으로 반영 완료.

## 코칭 기록
- 2027-01-02 · 조언 · gate_overdue · cks ch02(2일)·lml ch06(31일) · 학습자 답(답 없음)

## 지금 다루지 않는 것
- 폐쇄망 2계층 CA·`bind9`·Harbor·`cert-manager`·Istio `STRICT` mTLS — `security-pki-mtls` 소유 · 다시 볼 조건: 연계 실습 시
- Terraform·AWS PoC·GitHub Actions·OPA·`conftest` PR 가드레일 — `cicd-iac-guardrails` 소유 · 다시 볼 조건: 공급망 정책 자동화 연계 시
- Cilium eBPF·Hubble 심화·Argo Rollouts·FinOps — `k8s-ops-advanced` 소유 · 다시 볼 조건: CNI·관측 심화 필요 시
- OIDC(OpenID Connect·JWKS) 프로토콜 자체 심화 — 현재 G1 범위 밖(관심 메모) · 다시 볼 조건: G1 완료 후 별도 트랙 분리 시

## 볼 자료 (셋 이내)
- [security/01-02](../../../08_cloud/docs/kubernetes/security/01-02.ServiceAccount·워크로드%20신원·RBAC.md) — 2차 · 지금: 막힌 축 재검증·실습 대조 정본
- [cks-study-guide/02-01](../../../08_cloud/book/cks-study-guide/02-01.클러스터%20경계%20세우기%20—%20NetworkPolicy·CIS%20벤치마크·TLS%20Ingress.md) — 2차 · 지금: G1 Phase 3 미실행 실습 진입 정본
- Kubernetes 공식 보안 문서 (`https://kubernetes.io/docs/concepts/security/`) — 1차 · 지금: 실기 시험 공식 참조·CSR·RBAC 원전 대조

## 물어볼 곳
- Kubernetes Discuss (`https://discuss.kubernetes.io/`) 및 CNCF Slack `#sig-security`
