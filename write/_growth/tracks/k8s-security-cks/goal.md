# CKS 자격증·K8s 보안 실습

> DevOps·SRE·인프라 역량 강화 단기 3순위 트랙으로 [상위 방향](../../goal.md)(변하지 않는 근본)을 CNCF CKS 자격증과 Kubernetes 보안 실습에 적용한다. 단기 1~2순위 트랙과 병행해 조금씩 완주한다.

## 일정

- **계획 기간**: 2026-12-30 ~ 2027-02-03 (35d)
- **실제 진행**: 2026-12-30 ~ 진행 중 (-)
- **보관 위치**: 완료 후 `write/_growth/tracks/completed/k8s-security-cks/` 으로 이동



## 최종 목표

- 클러스터 경계·커널 격리(AppArmor·`seccomp`)·이미지 공급망·런타임 탐지의 원리를 근본 층위에서 설명한다.
- CNCF CKS 6개 도메인 실기 전 범위(NetworkPolicy·CIS·RBAC·PSA·`etcd`·공급망·Falco·Audit)를 구성하고 검증한다.
- 통신 차단·권한 거부·어드미션 거부·런타임 침해 증상을 보고 원인이 되는 계층과 설정을 진단해 조치한다.
- Killer.sh·Killercoda 실전 모의고사를 2시간 제한·공식 문서 참조 조건에서 합격선(67%) 이상으로 완주한다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1** | 2027-01-06 | - | **클러스터 설정·하드닝**(Cluster Setup 15% + Cluster Hardening 15%): `cks-study-guide/01-01~03-02` 와 NetworkPolicy·Ingress TLS·API 보안·SA·RBAC 정본을 소화한다. 기본 거부 `NetworkPolicy`(DNS 53 예외)·`kube-bench` CIS 조치·Ingress TLS·노드 메타데이터 차단·바이너리 SHA512 체크섬·CSR 사용자 발급·최소 권한 RBAC·`automountServiceAccountToken: false`·`kubeadm` 업그레이드 절차를 구현하고 깨뜨려 원인을 짚는다. `AuthenticationConfiguration`(`anonymous.conditions` 엔드포인트 제한)과 Cilium `ipBlock`·`namespaceSelector` 별도 원소 분리 및 `kube-apiserver` entity 격리를 설명하고 검증한다. |
| **G2** | 2027-01-15 | - | **시스템 하드닝·마이크로서비스 취약점 최소화**(System Hardening 10% + Minimize Microservice Vulnerabilities 20%): `cks-study-guide/04-01~05-02` 와 PSA·Admission·`container-security`(격리·탈출)·Kata·gVisor·Gatekeeper 정본을 소화한다. GCP 3VM(Ubuntu) 또는 자체 커널 VM 에서 AppArmor 프로파일 로드를, 로컬 OrbStack VM 에서 호스트 서비스·포트 축소와 `seccomp` `RuntimeDefault`·커스텀 프로파일 차단을 관측한다. 클러스터에서 `PodSecurity restricted` 강제(3단계 `warn` → `audit` → `enforce` 무중단 전환)·노드/네임스페이스 자원 보호(`evictionHard`·`ResourceQuota`·`LimitRange`) 확인·`etcd` 저장 암호화(`EncryptionConfiguration` 과 `etcdctl` 저장 암호문 확인)·`RuntimeClass` 샌드박스·Pod 간 mTLS 경계를 검증한다. User Namespaces(`hostUsers: false`)와 CEL 표현식 기반 `ValidatingAdmissionPolicy` 정책 강제도 함께 검증한다. |
| **G3** | 2027-01-24 | - | **공급망·런타임 보안·감사 로그**(Supply Chain Security 20% + Monitoring, Logging and Runtime Security 20%): `cks-study-guide/06-01~07-01` 과 이미지 공급망·런타임 보호·Audit Policy·Trivy·Cosign 정본을 소화한다. 멀티 스테이지·최소 베이스 이미지 경량화, Hadolint·Kubesec·Trivy·SBOM 정적 분석, digest 고정·`ImagePolicyWebhook` 차단 재현을 마친다. `KubeLinter` 매니페스트 정적 검사와 `bom`(`kubernetes-sigs/bom`) SPDX SBOM 생성도 검증한다. 정적 스캐너 버전 매칭과 실제 발동 조건을 가르기 위해 실행 컨테이너 클래스·라이브러리(shaded JAR 포함) 바이트코드 호출 경로 스캔, 클러스터 전체 Pod/initContainer 인벤토리 조회, DB 메타데이터 읽기 전용 집계 쿼리로 CVE Reachability 를 판정한다. EOL 프레임워크 환경에서 내장 웹서버(Tomcat) 보안 버전 핀을 고정할 때 멀티파트 상한(`maxPartCount`) 변경으로 생기는 `HTTP 200` 에러 마스킹과 경계값·WebSocket/SSE 호환성 회귀를 검증한다. `readOnlyRootFilesystem` 불변 컨테이너·Falco 커스텀 룰 탐지·`kube-apiserver` `AuditPolicy` 설정과 침해 행적 추적을 실습한다. |
| **G4** | 2027-02-03 | - | **실전 모의고사·블라인드 드릴·구두 방어**: Killer.sh(2회차)·Killercoda 시나리오를 2시간 실전 조건(공식 문서 참조만 허용, 합격선 67% 이상)으로 완주한다. 오답·시간 초과 항목을 도메인별 증상 역색인으로 묶고 사흘 뒤 블라인드 드릴과 6개 도메인 핵심 질문 3분 구두 방어로 검증한다. |



## 학습 문서·자료

트랙의 모든 문서를 다 읽지 않는다. 단계별 `cks-study-guide` 와 핵심 개념 정본을 먼저 소화하고 선택 문서는 막히거나 심화가 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본)

- **1단계 · 클러스터 설정·하드닝 (G1)**
  - [cks-study-guide/01-01](../../../08_cloud/book/cks-study-guide/01-01.CKS%20시험의%20범위와%20준비%20—%20자격증%20경로·출제%20도메인·시험%20환경.md) — CKS 자격증 경로·출제 도메인·시험 환경
  - [cks-study-guide/02-01](../../../08_cloud/book/cks-study-guide/02-01.클러스터%20경계%20세우기%20—%20NetworkPolicy·CIS%20벤치마크·TLS%20Ingress.md) — NetworkPolicy·`kube-bench` CIS·TLS Ingress
  - [cks-study-guide/02-02](../../../08_cloud/book/cks-study-guide/02-02.노드와%20접근%20지점%20지키기%20—%20메타데이터·바이너리%20검증.md) — 노드 포트 점검·메타데이터 차단·바이너리 체크섬
  - [cks-study-guide/03-01](../../../08_cloud/book/cks-study-guide/03-01.클러스터%20굳히기%20—%20API%20접근·CSR·RBAC.md) — API 접근 제어·CSR 사용자 발급·RBAC
  - [cks-study-guide/03-02](../../../08_cloud/book/cks-study-guide/03-02.파드%20권한과%20클러스터%20업그레이드%20—%20ServiceAccount·kubeadm.md) — ServiceAccount 최소 권한·`kubeadm` 업그레이드
  - [networking/04-01](../../../08_cloud/docs/kubernetes/networking/04-01.NetworkPolicy%20트래픽%20분할과%20CNI%20강제.md) — NetworkPolicy 트래픽 분할과 CNI 강제
  - [networking/01-01](../../../08_cloud/docs/kubernetes/networking/01-01.Ingress%20TLS·Secret%20갱신.md) — Ingress TLS·Secret 갱신과 CA 교체 경계
  - [security/01-01](../../../08_cloud/docs/kubernetes/security/01-01.TLS·API%20접근%20보안.md) — K8s API 서버 PKI·인증·접근 보안
  - [security/01-02](../../../08_cloud/docs/kubernetes/security/01-02.ServiceAccount·워크로드%20신원·RBAC.md) — ServiceAccount·워크로드 신원·RBAC
- **2단계 · 시스템 하드닝·마이크로서비스 취약점 최소화 (G2)**
  - [cks-study-guide/04-01](../../../08_cloud/book/cks-study-guide/04-01.노드%20호스트%20굳히기%20—%20패키지·계정·포트·AppArmor·seccomp.md) — 호스트 축소·계정·포트·AppArmor·`seccomp`
  - [cks-study-guide/05-01](../../../08_cloud/book/cks-study-guide/05-01.파드%20보안%20설정%20강제하기%20—%20securityContext·Pod%20Security%20Admission·Gatekeeper.md) — `securityContext`·PSA·OPA Gatekeeper
  - [cks-study-guide/05-02](../../../08_cloud/book/cks-study-guide/05-02.데이터와%20실행%20경계%20지키기%20—%20etcd%20암호화·런타임%20샌드박스·mTLS.md) — `etcd` 저장 암호화·`RuntimeClass`·mTLS
  - [security/02-01](../../../08_cloud/docs/kubernetes/security/02-01.PodSecurity·securityContext·PSA.md) — `PodSecurity restricted`·`securityContext` 강제
  - [security/03-01](../../../08_cloud/docs/kubernetes/security/03-01.Kyverno·Admission%20파이프라인과%20정책%20강제.md) — Admission 파이프라인과 정책 강제
  - [container-security/08-01](../../../08_cloud/book/container-security/08-01.컨테이너%20격리%20강화%20—%20샌드박싱의%20세%20갈래.md) — AppArmor·`seccomp`·샌드박싱 세 갈래
  - [container-security/09-01](../../../08_cloud/book/container-security/09-01.컨테이너%20격리%20깨뜨리기%20—%20설정%20하나로%20무너지는%20경계.md) — 잘못된 권한 설정과 컨테이너 탈출 경계
  - [virtualization/03-02](../../../02_os/docs/virtualization/03-02.Kata%20Containers·gVisor와%20컨테이너%20샌드박싱.md) — Kata Containers·gVisor 런타임 샌드박싱
- **3단계 · 공급망·런타임 보안·감사 로그 (G3)**
  - [cks-study-guide/06-01](../../../08_cloud/book/cks-study-guide/06-01.이미지%20작게%20만들고%20미리%20검사하기%20—%20베이스%20이미지·멀티%20스테이지·Hadolint·Kubesec.md) — 최소 이미지·멀티 스테이지·Hadolint·Kubesec
  - [cks-study-guide/06-02](../../../08_cloud/book/cks-study-guide/06-02.믿을%20수%20있는%20이미지만%20들이기%20—%20서명·digest·레지스트리%20허용%20목록·Trivy.md) — digest·서명·`ImagePolicyWebhook`·Trivy
  - [cks-study-guide/07-01](../../../08_cloud/book/cks-study-guide/07-01.실행%20중인%20클러스터%20지켜보기%20—%20Falco·불변%20컨테이너·감사%20로그.md) — Falco 탐지·불변 컨테이너·감사 로그
  - [container-security/06-02](../../../08_cloud/book/container-security/06-02.이미지%20공급망%20보안%20—%20빌드부터%20배포까지.md) — 이미지 빌드부터 배포까지 공급망 보안
  - [container-security/13-01](../../../08_cloud/book/container-security/13-01.컨테이너%20런타임%20보호%20—%20정상을%20정의해%20이상을%20잡다.md) — 컨테이너 런타임 정상 기준과 이상 탐지
  - [cmd/image/trivy](../../../07_devops/docs/cmd/image/trivy.md) — Trivy 취약점·SBOM·설정 스캔 명령 정본
  - [cmd/image/cosign](../../../07_devops/docs/cmd/image/cosign.md) — Cosign 이미지 서명·검증 명령 정본
  - [security/05-01](../../../08_cloud/docs/kubernetes/security/05-01.Audit%20Policy·감사%20로그와%20프록시·IAM%20추적%20경계.md) — `AuditPolicy`·감사 로그와 추적 경계
  - [audit/01-01](../../../06_observability/docs/audit/01-01.감사%20로그%20수집·불변%20보존·이상%20탐지%20경보%20파이프라인.md) — 감사 로그 수집·불변 보존·경보 파이프라인
- **4단계 · 실전 모의고사·블라인드 드릴·구두 방어 (G4)**
  - 1~3단계 필수 정본 전체와 Killer.sh·Killercoda 오답 역색인을 묶어 2시간 실전 조건과 3분 구두 방어로 검증한다.

### 선택 문서 (막힐 때·심화 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| 1단계 보조 | [networking-and-kubernetes/04-03](../../../08_cloud/book/networking-and-kubernetes/04-03.NetworkPolicy와%20DNS.md) · [kubernetes-up-and-running/14-01](../../../08_cloud/book/kubernetes-up-and-running/14-01.RBAC%20—%20인가를%20설계하고%20운영하는%20법.md) · [security/01-03](../../../08_cloud/docs/kubernetes/security/01-03.관리형%20K8s%20컨트롤%20플레인%20접근·사람%20IAM·RBAC%20매핑.md) · [cilium/12-01](../../../08_cloud/book/cilium-up-and-running/12-01.Cilium%20정책은%20라벨에서%20만든%20identity%20로%20허용을%20판정하고%20정책이%20붙으면%20기본%20거부가%20된다.md) · [kubernetes-patterns/24-01](../../../08_cloud/book/kubernetes-patterns/24-01.Network%20Segmentation%20—%20통신을%20필요한%20경로만%20남기기.md) · [kubernetes-patterns/26-01](../../../08_cloud/book/kubernetes-patterns/26-01.Access%20Control%20—%20RBAC으로%20누가%20무엇을%20할%20수%20있는지.md) · [container-security/11-01](../../../08_cloud/book/container-security/11-01.TLS로%20컴포넌트%20안전하게%20연결하기%20—%20키·인증서·CA의%20역할.md) · [proxy/01-04](../../../02_os/docs/proxy/01-04.SSL%20certificate%20chains·crt.md) · [network/01-05](../../../02_os/docs/network/01-05.사설%20Root%20CA·신뢰%20저장소%20배포.md) | NetworkPolicy 와 DNS 예외, RBAC 설계·운영, 관리형 IAM 매핑, CNI identity 정책 동작, 네트워크 분할·RBAC 패턴, TLS 키·인증서·CA 기초, 인증서 체인·중간 CA·OpenSSL 검증, 사설 Root CA·OS/JVM 신뢰 저장소 배포를 보강할 때 |
| 2단계 커널·호스트 | [kernel/01-01](../../../02_os/docs/kernel/01-01.cgroup%20v2.md) · [kernel/01-02](../../../02_os/docs/kernel/01-02.cgroup%20v2%20위임·rootless%20자원%20제한.md) · [kernel/03-01](../../../02_os/docs/kernel/03-01.SELinux.md) · [kernel/04-01](../../../02_os/docs/kernel/04-01.namespace%208종·구조·시스템%20콜.md) · [kernel/04-02](../../../02_os/docs/kernel/04-02.user%20namespace·UID%20매핑·rootless.md) · [container-security/02-01](../../../08_cloud/book/container-security/02-01.Linux%20시스템%20콜·권한·capability%20—%20컨테이너%20보안의%20바닥.md) · [cmd/container/01-03](../../../08_cloud/docs/cmd/container/01-03.docker%20그룹·소켓%20권한%20감사.md) · [kubernetes-patterns/23-01](../../../08_cloud/book/kubernetes-patterns/23-01.Process%20Containment%20—%20최소%20권한으로%20컨테이너를%20가두기.md) | cgroup v2·namespace·SELinux·capability 커널 바닥과 `docker` 소켓 권한 감사, 최소 권한 컨테이너 격리 패턴을 보강할 때 |
| 2단계 정책·암호화 | [kubernetes-up-and-running/20-01](../../../08_cloud/book/kubernetes-up-and-running/20-01.Policy%20and%20Governance%20—%20Gatekeeper%20로%20만들기%20전에%20막고%20만든%20뒤에%20세는%20법.md) · [container-security/12-01](../../../08_cloud/book/container-security/12-01.컨테이너에%20시크릿%20전달하기%20—%20다섯%20경로와%20root라는%20천장.md) · [istio-in-action/00-03](../../../08_cloud/book/istio-in-action/00-03.부록%20—%20신원%20문서를%20만드는%20네%20규격.md) · [istio-in-action/09-01](../../../08_cloud/book/istio-in-action/09-01.거의%20안전한%20기본값을%20닫아%20가는%20순서.md) · [cilium/14-01](../../../08_cloud/book/cilium-up-and-running/14-01.Transparent%20Encryption%20은%20노드%20사이%20트래픽을%20WireGuard%20로%20감싼다.md) · [kubernetes-patterns/20-01](../../../08_cloud/book/kubernetes-patterns/20-01.Configuration%20Resource%20—%20ConfigMap과%20Secret으로%20설정%20분리.md) · [kubernetes-patterns/25-01](../../../08_cloud/book/kubernetes-patterns/25-01.Secure%20Configuration%20—%20민감한%20설정을%20안전하게%20다루기.md) | Gatekeeper ConstraintTemplate, Secret base64 비암호화 한계·`pods` `create` 볼륨 우회 위험·`immutable: true` 점검, 시크릿 전달 경로·안전한 설정 패턴, SPIFFE 신원·Istio mTLS, Cilium WireGuard 암호화를 비교·점검할 때 |
| 3단계·4단계 보조 | [container-security/07-01](../../../08_cloud/book/container-security/07-01.이미지%20속%20소프트웨어%20취약점%20—%20CVE부터%20스캔%20운영까지.md) · [governance/패치·취약점 위험도](../../../07_devops/docs/governance/패치·취약점%20위험도.md) · [tomcat/02-01](../../../09_spring/docs/tomcat/02-01.Tomcat%20버전%20업그레이드·보안%20하드닝%20호환성.md) · [cncf-certification/01-01](../../../08_cloud/docs/cncf-certification/01-01.CKA%20대비·문제%20풀이%20전략.md) · [kubernetes-patterns/30-01](../../../08_cloud/book/kubernetes-patterns/30-01.Image%20Builder%20—%20클러스터%20안에서%20이미지를%20빌드하기.md) | 이미지 취약점 스캔·CVE Reachability 판정, 클러스터 내 이미지 빌드 패턴, 내장 Tomcat 보안 버전 핀 호환성 회귀 검증, CNCF 실기 시험 시간 배분·`kubectl` 단축 전략을 참고할 때 |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - CNCF `cncf/curriculum` `CKS_Curriculum.pdf` (v1.37, 6개 도메인)
    - Cluster Setup 15% · Cluster Hardening 15% · System Hardening 10%
    - Minimize Microservice Vulnerabilities 20% · Supply Chain Security 20%
    - Monitoring, Logging and Runtime Security 20%
  - Linux Foundation CKS 시험 규정 (선행 조건 CKA 합격·2시간·합격 기준 67%)
  - Kubernetes 공식 보안 문서(`NetworkPolicy`·`RBAC`·`PodSecurity`·`EncryptionConfiguration`·`AuditPolicy`·`RuntimeClass`·`ImagePolicyWebhook`)
  - CIS Kubernetes Benchmark(`kube-bench`) · AppArmor · `seccomp` 공식 문서
  - Trivy · Cosign · Falco · OPA Gatekeeper · KubeLinter 공식 문서 · `kubernetes-sigs/bom` 저장소
- **실습 환경·저장소**
  - 단기 1~2순위(`k8s-cluster-gitops`·`security-pki-mtls`)와 같은 GCP 3VM 을 재활용한다. 월 ₩50,000 상한과 1모듈 원칙을 지킨다.
  - AppArmor 프로파일 로드는 GCP 3VM(Ubuntu) 또는 자체 커널 VM 에서 수행한다. 로컬 OrbStack VM(Ubuntu + `kubeadm`)은 호스트 하드닝·`seccomp`·단기 드릴 전용으로 비용 ₩0 병행한다.
  - 실전 시간 제한 모의고사는 Killer.sh·Killercoda 로 수행한다.
- **제외 범위**
  - 폐쇄망 2계층 CA·`bind9`·Harbor·`cert-manager`·Istio `STRICT` mTLS 는 [security-pki-mtls](../security-pki-mtls/goal.md) 가 맡는다.
  - Terraform·AWS PoC·GitHub Actions·OPA·`conftest` PR 가드레일 파이프라인은 [cicd-iac-guardrails](../cicd-iac-guardrails/goal.md) 가 맡는다.
  - Cilium eBPF·Hubble 심화·Argo Rollouts·FinOps 는 [k8s-ops-advanced](../k8s-ops-advanced/goal.md) 가 맡는다.
  - 리눅스 네트워크 심화 18랩은 [network-linux-debug](../network-linux-debug/goal.md) 가 맡는다.
  - `_digest/` 전량 제외한다.



## 공부 방식

읽고 끝내지 않는다. 시험 명령 암기에 그쳐 원리를 놓치거나 개념만 읽고 2시간 실기 속도를 못 내는 문제를 막으려고 아래 여섯 단계를 매 단계 반복한다.

- 예측 먼저: 매니페스트·프로파일을 적용하기 전에 어느 계층에서 차단되거나 실패할지 자답한다.
- 정독·실습 (4-Phase): `cks-study-guide` 정본과 개념 정본을 대조해 GCP 3VM·로컬 Linux VM 에서 직접 구성한다.
- 깨뜨리기·조치: DNS 53 차단·SAN 불일치·PSA 거부·`ImagePolicyWebhook` 실패를 일으키고 원인을 짚어 복구한다.
- 증상 역색인: 오답·오류 로그·시간 초과 항목을 도메인별 원인 계층과 정본 절에 역으로 묶는다.
- 사흘 뒤 블라인드 드릴·모의고사: Killer.sh·Killercoda 를 2시간 제한·공식 문서 참조 조건으로 반복 완주한다.
- 3분 구두 방어: 6개 도메인 핵심 질문과 트레이드오프를 실측 근거로 3분 안에 설명한다.
- 실습 묶음 실행: `cks-study-guide` 이론·예측 단계에서 보류된 Phase 3 클러스터 실습은 `k8s-cluster-gitops`·`security-pki-mtls` GCP 3VM 가동 구간에 묶어 일괄 실행·실측한다.



## 진행 상태 정본

- [STATE.md](STATE.md) (`write/_growth/tracks/k8s-security-cks/STATE.md`)



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/k8s-security-cks/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·구현·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
