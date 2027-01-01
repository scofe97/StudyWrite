---
topic: k8s-security-cks
scope: durable
level: 입문
last_verified: null
blocked_count: null
next_lesson: "하루 넘긴 뒤 security/01-02 지연 검증 2문항 자답 → G1 Phase 3 실습 진입(cks-study-guide 02·03장 미실행 실습 묶음 포함)"
updated: 2027-01-01
---

# k8s-security-cks 학습 상태

## 미션 — 왜 이걸 배우는가
클러스터 경계·커널 격리(AppArmor·`seccomp`)·이미지 공급망·런타임 탐지를 근본 층위에서 설명·구성·진단한다. CNCF CKS 6개 도메인 실기 모의고사(Killer.sh·Killercoda)를 2시간 제한·공식 문서 참조 조건에서 합격선(67%) 이상으로 완주한다.

- **G1 (`2027-01-06`)**: 클러스터 설정·하드닝 — 진행 중 (`2026-12-30 ~ 2027-01-01` 개념 정본 4편 Phase 1·2 완료, 3편 지연 검증 2문항 완료).
- **G2 (`2027-01-15`)**: 시스템 하드닝·마이크로서비스 취약점 최소화 — 대기.
- **G3 (`2027-01-24`)**: 공급망·런타임 보안·감사 로그 — 대기.
- **G4 (`2027-02-03`)**: 실전 모의고사·블라인드 드릴·구두 방어 — 대기.

세부 목표·일정·학습 자료와 완료 후기 정본은 [goal.md](goal.md) 에 둔다.

## 현재 난이도 레벨
입문 — 트랙 착수 초기 미평가(`last_verified: null`) 상태다. G1 개념 정본 4편 Phase 1·2 대화형 학습과 3편 지연 검증 2문항을 마쳤으나 Phase 4 미통과 초기 기준을 유지한다(주 교재 기준 난이도와 동일).

## 이해 근거
- 3편(`security/01-01`) 하루 넘긴 지연 검증에서 `ca.key` 대 `etcd/ca.key` 분리(문항 1)와 CI/CD `notAfter` 검증(문항 2 전반)을 독립 통과했다.
- TLS·PKI(`fullchain`·`privkey`·루트/중간/리프·`kubelet` 10250 대 `6443`)와 볼륨 마운트(`subPath` inode 고정 대 `..data` 링크)는 짧은 단계별 좌우 화살표 도식과 Spring/일상 비유(여권·자필 서명, `@PostConstruct` 1회 로드, REST DTO 대 Entity 반환)를 함께 둘 때 이해가 가장 빨리 고정됐다.

## 막힌 지점
- **1편 · [networking/04-01](../../../08_cloud/docs/kubernetes/networking/04-01.NetworkPolicy%20트래픽%20분할과%20CNI%20강제.md)** (Phase 1·2 완료 · 문항 1 일치 / 문항 2 잘못 알던 인과·`보류`): 표준 NP 전역 강제 차단 불가 이유(NS 범위·Deny/우선순위 부재·허용 OR) · 파드별 허용 선배포 원리(선택 파드 1종 격리) · `ClusterNetworkPolicy` 3티어 평가 순서(`Admin`/`Baseline` `priority` 순 `if/else if`, 2티어 NP만 OR).
- **2편 · [networking/01-01](../../../08_cloud/docs/kubernetes/networking/01-01.Ingress%20TLS·Secret%20갱신.md)** (Phase 1·2 완료 · 문항 1 원인 일치·비교 `보류` / 문항 2 `보류`): 루트→중간→리프(`fullchain.pem`)와 `tls.key` 분리 · 폐쇄망 사내 Root CA 신뢰 저장소 배포 · 단방향 TLS 대 mTLS · `delete+create` 공백 대 `--dry-run=client | apply` · 리프 대 발급 CA 교체 이중 신뢰 3단계 순서.
- **3편 · [security/01-01](../../../08_cloud/docs/kubernetes/security/01-01.TLS·API%20접근%20보안.md)** (Phase 1·2 완료 + 하루 넘긴 지연 검증 2문항 완료 · 문항 1 `ca.key` 대 `etcd/ca.key` 분리 독립 통과 / 문항 2 CI/CD `notAfter` 검증 통과·`kubelet 10250` 서빙 수동 승인 부분 막힘): `kubelet` `10250` 서빙 인증서 수동 CSR 승인(`serverTLSBootstrap: true` · `SAN` 검토 · 신청 `kubelet` 대 승인 `kube-controller-manager` 분리).
- **4편 · [security/01-02](../../../08_cloud/docs/kubernetes/security/01-02.ServiceAccount·워크로드%20신원·RBAC.md)** (Phase 1·2 완료 · 문항 1 원인·비교 `도움받음` / 문항 2 원인 일치·비교 `도움받음`): 커스텀 `aud` 투사 토큰 1시간 `401` 원인(앱 1회 캐싱·`subPath` 바인드 마운트 고정) · 온라인 `TokenReview`(파드 삭제 즉시 차단) 대 오프라인 `OIDC JWKS`(`exp`까지 통과) · `IRSA`/`EKS Pod Identity`/`GKE` 제약 · `secrets` `list`·`watch` 전체 `data` 노출.
- **오늘 막힌 축(2027-01-01)**: `security/01-02` 지연 검증 대기 — 커스텀 `aud` 투사 토큰 1시간 `401`(`subPath` inode 고정·1회 캐싱), 온라인 `TokenReview` 대 오프라인 `OIDC JWKS`, 클라우드 신원 연동 제약, `secrets` `list`·`watch` 전체 `data` 노출 (`security/01-01` 잔여 막힘: `kubelet` `10250` 서빙 인증서 수동 CSR 승인).

## 미해결 질문
- OIDC(OpenID Connect·JWKS) 프로토콜 자체(발급·클레임·키 회전·서명 검증)를 추후 어느 별도 트랙·세션으로 분리해 학습할 것인가?
- `kubelet` `10250` 서빙 인증서 수동 CSR 승인 실패(`SAN` 불일치·미승인) 신호를 실제 클러스터 실습에서 어떻게 판별·조치할 것인가?
- `ClusterNetworkPolicy` 3티어 평가 순서(`Admin`/`Baseline`/NP) 환경에서 기본 거부 `NetworkPolicy` 와 DNS 53 예외가 의도대로 조합되는가?

## 다음 레슨 후보 + 고른 이유
- **1순위 — 하루 넘긴 뒤 4편(`security/01-02`) 지연 검증 2문항 자답**: Phase 1·2 에서 `도움받음` 으로 닫힌 4개 축을 장기 기억으로 고정한 뒤 다음 단계로 넘어가기 위해서다.
- **2순위 — `k8s-security-cks` G1 Phase 3 실습 진입** (`cks-study-guide` 02·03장 미실행 실습 묶음 포함): 개념 정본 4편 이해를 클러스터 설정·깨뜨리기·조치 실측으로 전환해 G1 달성 기준을 채우기 위해서다.
- **관심 메모**: OIDC(OpenID Connect·JWKS) 프로토콜 별도 학습 희망.
- **참고**: 인증서·트랙 보강 브리프(3개 축)는 2027-01-01 커밋 `70a807dc27` 으로 반영 완료.

## 지금 다루지 않는 것
- 폐쇄망 2계층 CA·`bind9`·Harbor·`cert-manager`·Istio `STRICT` mTLS — `security-pki-mtls` 소유 · 다시 볼 조건: 해당 트랙과 연계 실습 시
- Terraform·AWS PoC·GitHub Actions·OPA·`conftest` PR 가드레일 — `cicd-iac-guardrails` 소유 · 다시 볼 조건: 공급망 정책 자동화 연계 시
- Cilium eBPF·Hubble 심화·Argo Rollouts·FinOps — `k8s-ops-advanced` 소유 · 다시 볼 조건: CNI·관측 심화 필요 시
- OIDC(OpenID Connect·JWKS) 프로토콜 자체 심화 — 현재 G1 범위 밖(관심 메모) · 다시 볼 조건: G1 완료 후 별도 트랙·세션 분리 시

## 볼 자료 (셋 이내)
- [security/01-02](../../../08_cloud/docs/kubernetes/security/01-02.ServiceAccount·워크로드%20신원·RBAC.md) — 2차 · 지금: 하루 넘긴 지연 검증 2문항 대상
- [cks-study-guide/02-01](../../../08_cloud/book/cks-study-guide/02-01.클러스터%20경계%20세우기%20—%20NetworkPolicy·CIS%20벤치마크·TLS%20Ingress.md) — 2차 · 지금: G1 Phase 3 미실행 실습 묶음 진입 정본
- Kubernetes 공식 보안 문서 (`https://kubernetes.io/docs/concepts/security/`) — 1차 · 지금: 실기 시험 공식 참조 기준 및 CSR·RBAC 원전 대조

## 물어볼 곳
- Kubernetes Discuss (`https://discuss.kubernetes.io/`) 및 CNCF Slack `#sig-security`
