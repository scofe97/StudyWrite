# K8s 보안 감사·침해 대응

> [상위 방향](../../goal.md)(변하지 않는 근본)을 운영 Kubernetes 클러스터 보안 현황 감사·침해 흔적 헌팅·무중단 하드닝에 적용하는 업무 주도 보조 트랙이다.

## 일정

- **예상 기간**: 14d (2주)
- **실제 진행**: 착수 대기 (-)
- **보관 위치**: 완료 후 `write/_growth/tracks/completed/security-k8s-audit/` 으로 이동



## 최종 목표

- 자격증명 탈취부터 `etcd`·`Secret` 연쇄 유출과 권한 영속화로 이어지는 침해 경로와 5겹 방어 정책을 설명한다.
- 운영 서비스 영향 `0` 인 읽기 전용 감사 절차로 5대 영역 현황과 증빙을 전수 추출한다. 대상은 자격증명·토큰, `etcd`·`Secret`, RBAC·`6443`, 침해 흔적, 망분리·`NetworkPolicy` 사각지대다.
- 특정 시점 전후의 Audit Log·런타임·호스트 네트워크 흔적을 교차 헌팅한다. 이상 징후를 발견하면 파드 삭제 없이 휘발성·비휘발성 증거를 동결·격리한다.
- 조치별 서비스 영향도(재기동·Watch 부하·트래픽 차단)를 판정해 GCP `kubeadm` 3VM 에서 무중단 키 회전·Secret 교체를 완주한다. `EncryptionConfiguration`·`default-deny` `NetworkPolicy` 전환과 롤백을 검증한 뒤 3분 안에 구두 방어한다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1** | 1주차 전반 (+3d) | - | **취약·침해 시드 클러스터 구축과 위협 경로 해부**: GCP `k8s-cluster` 3VM 위에 평문 `etcd`, 잔존 레거시 SA Secret·`bootstrap-token-*`, 과권한 `ClusterRoleBinding`(`cluster-admin`·전역 `secrets` `list`), `ConfigMap`·Pod `env` 평문 자격증명, 비인가 CSR·특권 파드·외부 아웃바운드 흔적, `NetworkPolicy` 미적용·반쪽 잠금 사각지대를 시드로 심는다. 각 취약점이 실제 침해에서 어떻게 악용되는지 설명한다. 이어서 STRIDE 6축 위협 모델링(5대 신뢰 경계·단일 취약점→클러스터 장악 공격 연쇄·4층 보완 통제) 기준표를 작성해 잔여 위험을 정리한다. |
| **G2** | 1주차 후반 (+7d) | - | **서비스 무영향 읽기 전용 전수 감사와 증빙 추출**: 운영 워크로드를 건드리지 않는 읽기 전용 명령과 `jq` 쿼리로 4개 영역을 전수 추출한다. 호스트 `kubeconfig`·인증서 만료·`O=system:masters`·레거시 SA 토큰·임시 토큰 만료 플래그를 점검한다. `etcd` 클라이언트·피어 mTLS·`2379`·`2380` 바인딩·`EncryptionConfiguration` 적용 여부·평문 민감정보 목록을 확인한다. 과권한 RBAC·미사용 SA·CSR 승인 주체·`6443` 노출과 허용 IP 를 추출한다. 망분리 격리 경계와 미적용·미선택·Egress 누락 `NetworkPolicy` 사각지대를 집계해 점검 결과표와 조치 영향도 판정표를 작성한다. |
| **G3** | 2주차 전반 (+11d) | - | **침해 흔적 사후 헌팅과 무삭제 초동 격리·증거 보존**: 지정 시점 전후의 `AuditEvent` JSON 과 노드 `auth.log`·`last`·`ss`·`conntrack`·CRI 이미지 `repoDigests` 를 교차 추적해 비인가 계정·키 발급, 대량 Secret 조회, 변조 파드, C2 아웃바운드를 식별한다. 특이사항 파드를 `kubectl delete` 하거나 노드를 `drain` 하지 않고 격리 라벨 전용 빈 `[]` Ingress·Egress `NetworkPolicy` 선적용(Egress 틈 차단) 및 노드 `cordon` → 라벨 전환으로 컨트롤러·Service 분리 → Kubelet `/checkpoint`·호스트 소켓 휘발성 동결 → 로그·`etcd`·볼륨 스냅샷 `SHA-256` 해시 봉인 순서를 리허설한다. |
| **G4** | 2주차 후반 (+14d) | - | **무중단 보안 조치·키 회전·롤백 리허설과 구두 방어**: HA·멀티노드 기준 `EncryptionConfiguration` 적용과 4국면 무중단 키 회전(`etcdctl` 암호문 접두사 확인·배치 재암호화 부하 통제), SA 서명 키 이중 키 교체, K8s `Secret` 주입 방식별(`env`·볼륨 `..data`·`subPath`) 무중단 교체를 완주한다. 플로우 확인 뒤 `default-deny` `NetworkPolicy`(CoreDNS 53 예외) 단계 적용과 즉시 롤백을 검증한다. 5대 점검 항목의 관리 정책과 트레이드오프를 3분 구두 방어로 검증한 뒤 GCP 3VM 을 `terraform destroy` 해 고정비 `$0` 에 복귀한다. |



## 학습 문서·자료

트랙의 모든 문서를 다 읽지 않는다. 단계별 필수 정본을 먼저 소화하고 선택 문서는 막히거나 심화가 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본)

- **1단계 · 취약·침해 시드 구축과 위협 경로 해부 (G1)**
  - [security/01-01](../../../08_cloud/docs/kubernetes/security/01-01.TLS·API%20접근%20보안.md) — K8s API 서버 PKI·클라이언트 인증서와 `6443` 접근 보안
  - [security/01-02](../../../08_cloud/docs/kubernetes/security/01-02.ServiceAccount·워크로드%20신원·RBAC.md) — ServiceAccount·투사 토큰과 최소 권한 RBAC
  - [security/01-03](../../../08_cloud/docs/kubernetes/security/01-03.관리형%20K8s%20컨트롤%20플레인%20접근·사람%20IAM·RBAC%20매핑.md) — 컨트롤 플레인 접근·사람 IAM·RBAC 매핑과 `O=system:masters` 경계
  - [networking/02-02](../../../08_cloud/docs/kubernetes/networking/02-02.클러스터%20망%20분리와%20API%20서버%20주소%20변경.md) — 클러스터 망 분리·컴포넌트 바인딩과 API 서버 주소 경계
  - [security/06-01](../../../08_cloud/docs/kubernetes/security/06-01.STRIDE%20기반%20Kubernetes%20위협%20모델링.md) — 5대 신뢰 경계·STRIDE 6축 위협 분해·공격 연쇄·4층 보완 통제
- **2단계 · 서비스 무영향 전수 감사와 망분리·정책 사각지대 (G2)**
  - [security/05-04](../../../08_cloud/docs/kubernetes/security/05-04.보안%20현황%20전수%20감사·망분리%20클러스터%20경계.md) — 5대 영역 읽기 전용 전수 감사, 조치 영향도 판정, 망분리 격리와 `NetworkPolicy` 사각지대
  - [security/04-01](../../../08_cloud/docs/kubernetes/security/04-01.etcd%20접근%20통제·EncryptionConfiguration·무중단%20키%20회전.md) — `etcd` mTLS·바인딩 감사, `EncryptionConfiguration`·KMS v2, 4국면 키 회전
  - [networking/04-01](../../../08_cloud/docs/kubernetes/networking/04-01.NetworkPolicy%20트래픽%20분할과%20CNI%20강제.md) — `NetworkPolicy` 트래픽 분할, 기본 거부 동작과 CNI 강제
- **3단계 · 침해 흔적 사후 헌팅과 무삭제 초동 격리·증거 보존 (G3)**
  - [security/05-03](../../../08_cloud/docs/kubernetes/security/05-03.침해%20흔적%20헌팅·초동%20격리·증거%20보존.md) — `AuditEvent` 4축 헌팅, 호스트·CRI 교차 추적, 무삭제 격리와 `SHA-256` 봉인
  - [security/05-01](../../../08_cloud/docs/kubernetes/security/05-01.Audit%20Policy·감사%20로그와%20프록시·IAM%20추적%20경계.md) — `AuditPolicy` 수준 설계와 프록시·IAM 행위자 추적 경계
  - [security/05-02](../../../08_cloud/docs/kubernetes/security/05-02.컨테이너%20포렌식%20체크포인팅과%20Kubelet%20Checkpoint%20API.md) — 컨테이너 포렌식 체크포인팅과 Kubelet `/checkpoint` API 휘발성 동결
  - [audit/01-01](../../../06_observability/docs/audit/01-01.감사%20로그%20수집·불변%20보존·이상%20탐지%20경보%20파이프라인.md) — 감사 로그 수집·불변 보존(WORM)·이상 탐지 경보 파이프라인
- **4단계 · 무중단 보안 조치·키 회전·롤백 리허설과 구두 방어 (G4)**
  - [secrets/01-03](../../../07_devops/docs/secrets/01-03.암호화%20키%20수명주기와%20회전·폐기%20정책.md) — 봉투 암호화·키 수명주기와 무중단 회전·폐기 정책(`security/04-01` HA 4국면 회전과 병행)
  - [secrets/02-01](../../../07_devops/docs/secrets/02-01.운영%20자격증명%20일괄%20교체%20절차.md) — 운영 자격증명 일괄 교체·공존 창과 `Secret` 주입 방식별 무중단 반영
  - `k8s-practice-manifest`(`labs/`·`scripts/`, 구현 예정) — 시드 주입·읽기 전용 감사 스크립트. 초동 격리·무중단 회전 리허설도 함께 둔다.

### 선택 문서 (막힐 때·심화 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| CKS 실기·감사 보조 | [cks-study-guide/02-01](../../../08_cloud/book/cks-study-guide/02-01.클러스터%20경계%20세우기%20—%20NetworkPolicy·CIS%20벤치마크·TLS%20Ingress.md) · [cks-study-guide/03-01](../../../08_cloud/book/cks-study-guide/03-01.클러스터%20굳히기%20—%20API%20접근·CSR·RBAC.md) · [cks-study-guide/05-02](../../../08_cloud/book/cks-study-guide/05-02.데이터와%20실행%20경계%20지키기%20—%20etcd%20암호화·런타임%20샌드박스·mTLS.md) · [cks-study-guide/07-01](../../../08_cloud/book/cks-study-guide/07-01.실행%20중인%20클러스터%20지켜보기%20—%20Falco·불변%20컨테이너·감사%20로그.md) | CIS 벤치마크·CSR·RBAC·`etcd` 암호화·Falco·감사 로그의 실기 절차와 명령을 보강할 때 |
| 시크릿 외부화 | [secrets/01-01](../../../07_devops/docs/secrets/01-01.CI-CD·GitOps%20자격증명%20통합.md) · [secrets/01-02](../../../07_devops/docs/secrets/01-02.GitOps%20시크릿%20관리%20패턴%20비교.md) | 평문 `Secret` 외부화 패턴(ESO·Sealed Secrets)을 대조할 때 |
| 거버넌스·정기 감사 | [governance/변경 관리](../../../07_devops/docs/governance/변경%20관리.md) · [governance/패치·취약점 위험도](../../../07_devops/docs/governance/패치·취약점%20위험도.md) · [governance/접근 권한 정기 검토](../../../07_devops/docs/governance/접근%20권한%20정기%20검토.md) · [governance/감사 증적](../../../07_devops/docs/governance/감사%20증적.md) | 조치 우선순위·변경 승인·정기 권한 검토와 감사 증적 보존 기준을 대조할 때 |
| 인접 보안 트랙 | [security-pki-mtls](../security-pki-mtls/goal.md) · [k8s-security-cks](../k8s-security-cks/goal.md) | 폐쇄망 PKI·Harbor·Istio mTLS 트랙 및 CKS 6도메인 자격증 트랙과의 역할 경계를 확인할 때 |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - Kubernetes 저장 암호화: `Encrypting Confidential Data at Rest` · `KMS provider v2`
  - Kubernetes 감사·포렌식: `Auditing` · `Kubelet Checkpoint API`
  - Kubernetes 인증·인가: `Managing Service Accounts` · `Using RBAC Authorization`
  - Kubernetes CSR·네트워크: `Certificate Signing Requests` · `Network Policies`
  - `etcd` Security Model(mTLS) 공식 문서 · CIS Kubernetes Benchmark
- **실습 환경·저장소**
  - 단기 트랙(`k8s-cluster-gitops`·`security-pki-mtls`·`k8s-security-cks`)과 같은 GCP `k8s-cluster` 3VM 단일 기준을 쓴다.
  - `pd-standard` 로 월 ₩50,000 상한 내 1모듈 `apply→완주→destroy` 를 지킨다. 완료 즉시 `terraform destroy` 로 고정비 `$0` 에 복귀한다.
  - 실습 코드·스크립트는 [`k8s-practice-manifest`](https://github.com/scofe97/k8s-practice-manifest)(`labs/`·`scripts/`)에 둔다.
- **제외 범위**
  - 사설 2계층 CA·폐쇄망 Harbor·`cert-manager`·Istio `STRICT` mTLS 는 [security-pki-mtls](../security-pki-mtls/goal.md) 로 분리한다.
  - AppArmor·`seccomp`·Trivy·Cosign 공급망·2시간 CKS 실기 모의고사는 [k8s-security-cks](../k8s-security-cks/goal.md) 로 분리한다.
  - 고객사 운영 환경 직접 실행과 `_digest/` 전량은 제외한다.
  - 운영 DB·SSH 일괄 회전 자동화·Atlantis PR 거버넌스·감사 증적 파이프라인은 `cicd-governance-ops` 소관으로 분리한다.



## 공부 방식

읽고 끝내지 않는다. 성급한 파드 삭제나 무검증 정책 강제로 증거 인멸과 장애를 내는 문제를 막으려고 아래 다섯 단계를 반복한다.

- 예측 먼저: 시드 취약점이 어느 계층에서 악용되고 어떤 조치에서 재기동·통신 차단이 생기는지 자답으로 적는다.
- 읽기 전용 실측·헌팅: 서비스 영향 `0` 인 조회 명령과 `jq` 쿼리로 5대 영역 증빙을 추출하고 Audit·런타임·호스트 로그를 교차 추적한다.
- 무삭제 격리·영향도 판정 조치: 파드 삭제 없이 동결·라벨 분리·차폐·해시 봉인을 리허설한다. 영향도 판정표 순서대로 무중단 키 회전·Secret 교체·`default-deny` 전환과 롤백을 완주한다.
- 증상·조치 역색인: 키 순서 역전 복호화 실패, `subPath` 미갱신, DNS 53 차단, `401` 만료 오류를 원인 계층과 정본 절에 묶는다.
- 사흘 뒤 블라인드 드릴과 3분 구두 방어로 5대 점검 항목의 관리 정책·영향도 판정·초동 격리 순서를 검증한다.



## 진행 상태 정본

- `write/_growth/tracks/security-k8s-audit/STATE.md`



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/security-k8s-audit/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·실습·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
