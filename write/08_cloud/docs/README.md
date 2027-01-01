---
title: 08_cloud/docs MOC — 공식 문서·제품 사이트 정독
tags: [moc, cloud, official-docs, kubernetes, cncf-certification, public-cloud]
status: final
related:
  - ../README.md
  - kubernetes/README.md
  - openshift/README.md
  - cncf-certification/README.md
  - istio/README.md
  - cilium/README.md
  - public-cloud/README.md
  - karpenter/README.md
  - keda/README.md
  - knative/README.md
  - chaos-mesh/README.md
  - docker/README.md
  - cmd/README.md
updated: 2027-01-01
---

# 08_cloud/docs

---

> 공식 문서나 제품 사이트를 1차 자료로 삼아 공통 개념 정본을 한 편씩 쌓는 자리입니다. 책 고유의 흐름과 심화 사례는 [book/](../book/) 정독 노트로 잇습니다.

## 폴더 규칙

> 바로 아래에는 제품(사이트)마다 폴더를 하나씩 둡니다. 공식 문서를 다시 폈을 때 그 제품의 노트가 어디 있는지 고민하지 않게 하려는 규약입니다.

| 폴더 | 1차 자료 |
|------|----------|
| [kubernetes/](kubernetes/README.md) | kubernetes.io 공식 문서 |
| [openshift/](openshift/README.md) | Red Hat OpenShift Container Platform 공식 문서 (`docs.redhat.com`) |
| [cncf-certification/](cncf-certification/README.md) | CNCF·Linux Foundation 자격증 커리큘럼·시험 안내 |
| [istio/](istio/README.md) | istio.io 공식 문서 |
| [cilium/](cilium/README.md) | Cilium 공식 문서 (`docs.cilium.io`) |
| [public-cloud/](public-cloud/README.md) | AWS·GCP·Azure 등 클라우드 공급자·FinOps 공식 문서 |
| [karpenter/](karpenter/README.md) | Karpenter 공식 문서 (`karpenter.sh`) |
| [keda/](keda/README.md) | KEDA 공식 문서 (`keda.sh`) |
| [knative/](knative/README.md) | Knative 공식 문서 (`knative.dev`) |
| [chaos-mesh/](chaos-mesh/README.md) | Chaos Mesh 공식 문서 (`chaos-mesh.org`) |
| [docker/](docker/README.md) | docs.docker.com 공식 문서 |

Helm·Kustomize 와 Argo Rollouts 는 쿠버네티스 위에서 쓰지만 플랫폼보다 전달 절차에 속해서 [07_devops](../../07_devops/README.md) 로 옮겼습니다. 각각 [`helm/`](../../07_devops/docs/helm/README.md)·[`kustomize/`](../../07_devops/docs/kustomize/README.md) 개념 폴더와 [Blue/Green 무중단 전환과 아키텍처 결정 기록](../../07_devops/book/aic_ai-infra-claude/05-02.Blue-Green%20%EB%AC%B4%EC%A4%91%EB%8B%A8%20%EC%A0%84%ED%99%98%EA%B3%BC%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98%20%EA%B2%B0%EC%A0%95%20%EA%B8%B0%EB%A1%9D.md)·[점진적 배포 Canary와 claude-context](../../07_devops/book/aic_ai-infra-claude/06-02.%EC%A0%90%EC%A7%84%EC%A0%81%20%EB%B0%B0%ED%8F%AC%20Canary%EC%99%80%20claude-context.md) 정독 노트에 있습니다.

[`cmd/`](cmd/README.md) 는 제품 폴더가 아니라 컨테이너·쿠버네티스 명령어 시트 자리입니다. 지금은 `container/` 에 docker·podman·nerdctl 시트 여섯 편이 있고, 나머지는 분류와 후보 명령만 정해 두었습니다.

제품 안의 하위 폴더 규칙은 그 폴더의 README 가 정합니다. `kubernetes/` 는 문서를 여덟 묶음 폴더(`architecture/`·`scheduling/`·`operations/`·`api/`·`workloads/`·`networking/`·`storage/`·`security/`)에 나눕니다. 각 편 파일명에는 `{장}-{절}.` 번호를 붙입니다. 새 제품을 다루게 되면 그 제품 폴더를 만들고 이 표에 한 줄을 더합니다. 제품 단위의 예외는 [`public-cloud/`](public-cloud/README.md) 하나이며, 공급자별 폴더를 나누지 않고 공통 개념 축으로 묶어 둡니다.



## 문서 목록

> 제품별 현재 본문 96편입니다(README·STATE·`cmd/` 제외). 각 제품 README 에 읽기 순서와 경계가 있습니다.

- `istio/` 13편 — 01 데이터 플레인 · 02 컨트롤 플레인 · 03 트래픽 관리 · 04 확장 · 05 보안 · 06 관측성
- `knative/` 4편 — 01 Serving · 02 Eventing
- `cilium/` 1편 — 01 서비스 메시와 데이터패스

### kubernetes

묶음마다 장 번호와 다루는 주제만 적습니다. 편 이름과 아직 쓰지 않은 후보는 [kubernetes/README.md](kubernetes/README.md) 에 있습니다.

- 아키텍처 — 01 노드(kubelet·클러스터 소속) · 02 파드 실행 바닥(CRI·crictl·샌드박스·이미지 pull·Wasm 런타임) · 03 컨트롤 루프·SSA·Operator 패턴
- 스케줄링·축출 — 01 노드 압박 축출과 디스크 관리 · 02 GPU 노드(Device Plugin·Container Toolkit·DRA·GPU 공유)
- 클러스터 운영 — 01 설치와 노드 수명 · 02 etcd 와 업그레이드 · 03 관측과 진단(지표·debug·attach·static pod) · 04 멀티 클러스터(Rancher·K9s·프록시·GitOps) · 05 배포 모델 선택
- API — 01 접속과 인증 · 02 조회와 출력 · 03 API 서버 상태 · 04 List-Watch·Informer·resourceVersion·410 Gone · 05 API 그룹·버전 수명주기·Deprecation
- 워크로드 — 01 파드 수명과 갱신(파드 템플릿 변경·재기동) · 02 자원 한도와 장애 사례 · 03 수평 확장(HPA·VPA 경계)
- 네트워킹
  - 01 Service·Ingress·cert-manager·mTLS 운영·진단 · 02 CNI·가상화 네트워크(포트 보안·오버레이·망 분리·API 주소 변경)
  - 03 Ingress 이전·외부 연결(Istio·Gateway API) · 04 트래픽 분할·NetworkPolicy · 05 CoreDNS·DNS 디버깅
- 스토리지 — 01 PVC 수명과 장애(CSI 교체·PV 이전) · 02 CSI 아키텍처·CSIDriver·VolumeAttachment
- 보안
  - 01 신원·인가(TLS·API·SA·RBAC·관리형 IAM) · 02 파드 보안(PodSecurity·securityContext·PSA)
  - 03 정책 강제(Kyverno·Admission) · 04 비밀·암호화(etcd 접근 통제·EncryptionConfiguration·키 회전)
  - 05 감사·포렌식·점검(Audit Policy·체크포인팅·침해 헌팅·전수 감사) · 06 위협 모델링(STRIDE)

### 그 밖 제품

| 제품 | 폴더 | 묶음·번호 | 제목 |
|------|------|------|------|
| openshift | (바로 아래) | 01-01 | [OpenShift TLS 인증서 전파](openshift/01-01.Ingress%C2%B7Route%20TLS%20%EC%9D%B8%EC%A6%9D%EC%84%9C%20%EC%A0%84%ED%8C%8C.md) |
| openshift | (바로 아래) | 02-01 | [OpenShift SCC와 PSA](openshift/02-01.SCC%C2%B7%EC%9E%84%EC%9D%98%20UID%C2%B7PSA%20%EC%97%B0%EB%8F%99.md) |
| openshift | (바로 아래) | 03-01 | [OpenShift 레지스트리 설정](openshift/03-01.%EC%9D%B4%EB%AF%B8%EC%A7%80%20%EB%A0%88%EC%A7%80%EC%8A%A4%ED%8A%B8%EB%A6%AC%C2%B7insecureRegistries%C2%B7additionalTrustedCA.md) |
| cncf-certification | (바로 아래) | 01-01 | [CKA 대비·문제 풀이 전략](cncf-certification/01-01.CKA%20%EB%8C%80%EB%B9%84%C2%B7%EB%AC%B8%EC%A0%9C%20%ED%92%80%EC%9D%B4%20%EC%A0%84%EB%9E%B5.md) |
| istio | (바로 아래) | 01-01 | [사이드카 트래픽 가로채기·iptables 체인](istio/01-01.%EC%82%AC%EC%9D%B4%EB%93%9C%EC%B9%B4%20%ED%8A%B8%EB%9E%98%ED%94%BD%20%EA%B0%80%EB%A1%9C%EC%B1%84%EA%B8%B0%C2%B7iptables%20%EC%B2%B4%EC%9D%B8.md) |
| istio | (바로 아래) | 01-02 | [사이드카 시동·종료 순서](istio/01-02.%EC%82%AC%EC%9D%B4%EB%93%9C%EC%B9%B4%20%EC%8B%9C%EB%8F%99%C2%B7%EC%A2%85%EB%A3%8C%20%EC%88%9C%EC%84%9C.md) |
| istio | (바로 아래) | 01-03 | [Ambient 모드·ztunnel·waypoint](istio/01-03.Ambient%20%EB%AA%A8%EB%93%9C%C2%B7ztunnel%C2%B7waypoint.md) |
| istio | (바로 아래) | 02-01 | [xDS 동기화 프로토콜](istio/02-01.xDS%20%EB%8F%99%EA%B8%B0%ED%99%94%20%ED%94%84%EB%A1%9C%ED%86%A0%EC%BD%9C.md) |
| istio | (바로 아래) | 03-01 | [VirtualService 라우팅](istio/03-01.VirtualService%20%EB%9D%BC%EC%9A%B0%ED%8C%85.md) |
| istio | (바로 아래) | 03-02 | [Gateway·TLS 종료·ext-authz](istio/03-02.Gateway%C2%B7TLS%20%EC%A2%85%EB%A3%8C%C2%B7ext-authz.md) |
| istio | (바로 아래) | 03-03 | [장애 주입·서킷 브레이커 검증](istio/03-03.%EC%9E%A5%EC%95%A0%20%EC%A3%BC%EC%9E%85%C2%B7%EC%84%9C%ED%82%B7%20%EB%B8%8C%EB%A0%88%EC%9D%B4%EC%BB%A4%20%EA%B2%80%EC%A6%9D.md) |
| istio | (바로 아래) | 04-01 | [WasmPlugin 확장](istio/04-01.WasmPlugin%20%ED%99%95%EC%9E%A5.md) |
| istio | (바로 아래) | 05-01 | [PeerAuthentication·mTLS 전환과 진단](istio/05-01.PeerAuthentication%C2%B7mTLS%20%EC%A0%84%ED%99%98%EA%B3%BC%20%EC%A7%84%EB%8B%A8.md) |
| istio | (바로 아래) | 05-02 | [AuthorizationPolicy·L7 인가와 평가 순서](istio/05-02.AuthorizationPolicy%C2%B7L7%20%EC%9D%B8%EA%B0%80%EC%99%80%20%ED%8F%89%EA%B0%80%20%EC%88%9C%EC%84%9C.md) |
| istio | (바로 아래) | 06-01 | [Envoy L7 메트릭·Spring Boot Actuator 통합 관측](istio/06-01.Envoy%20L7%20%EB%A9%94%ED%8A%B8%EB%A6%AD%C2%B7Spring%20Boot%20Actuator%20%ED%86%B5%ED%95%A9%20%EA%B4%80%EC%B8%A1.md) |
| istio | (바로 아래) | 06-02 | [분산 추적·Telemetry API와 헤더 전파 경계](istio/06-02.%EB%B6%84%EC%82%B0%20%EC%B6%94%EC%A0%81%C2%B7Telemetry%20API%EC%99%80%20%ED%97%A4%EB%8D%94%20%EC%A0%84%ED%8C%8C%20%EA%B2%BD%EA%B3%84.md) |
| istio | (바로 아래) | 06-03 | [Kiali 토폴로지·설정 검증](istio/06-03.Kiali%20%ED%86%A0%ED%8F%B4%EB%A1%9C%EC%A7%80%C2%B7%EC%84%A4%EC%A0%95%20%EA%B2%80%EC%A6%9D.md) |
| cilium | (바로 아래) | 01-01 | [Cilium Sidecarless 서비스 메시와 Ambient 비교](cilium/01-01.Cilium%20Sidecarless%20%EC%84%9C%EB%B9%84%EC%8A%A4%20%EB%A9%94%EC%8B%9C%EC%99%80%20Ambient%20%EB%B9%84%EA%B5%90.md) |
| public-cloud | (바로 아래) | 01-01 | [AWS IAM 정책·역할·STS](public-cloud/01-01.AWS%20IAM%20정책·역할·STS.md) |
| public-cloud | (바로 아래) | 02-01 | [AWS VPC·Transit Gateway·PrivateLink](public-cloud/02-01.AWS%20VPC·Transit%20Gateway·PrivateLink.md) |
| public-cloud | (바로 아래) | 02-02 | [GCP IAP·AWS SSM 프록시 터널 접속](public-cloud/02-02.GCP%20IAP·AWS%20SSM%20프록시%20터널%20접속.md) |
| public-cloud | (바로 아래) | 03-01 | [AWS DR·Multi-Region·RDS PITR](public-cloud/03-01.AWS%20DR·Multi-Region·RDS%20PITR.md) |
| public-cloud | (바로 아래) | 03-02 | [AWS EBS 볼륨 유형·버스트·성능](public-cloud/03-02.AWS%20EBS%20볼륨%20유형·버스트·성능.md) |
| public-cloud | (바로 아래) | 04-01 | [AWS 비용 최적화·태깅](public-cloud/04-01.AWS%20비용%20최적화·태깅.md) |
| public-cloud | (바로 아래) | 04-02 | [K8s FinOps·OpenCost·Right-sizing](public-cloud/04-02.K8s%20FinOps·OpenCost·Right-sizing.md) |
| karpenter | (바로 아래) | 01-01 | [Karpenter 아키텍처·NodePool·EC2NodeClass](karpenter/01-01.Karpenter%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98%C2%B7NodePool%C2%B7EC2NodeClass.md) |
| karpenter | (바로 아래) | 01-02 | [Karpenter Consolidation·Disruption·PDB 운영](karpenter/01-02.Karpenter%20Consolidation%C2%B7Disruption%C2%B7PDB%20%EC%9A%B4%EC%98%81.md) |
| keda | (바로 아래) | 01-01 | [KEDA 아키텍처·ScaledObject·Scale-to-Zero](keda/01-01.KEDA%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98%C2%B7ScaledObject%C2%B7Scale-to-Zero.md) |
| knative | (바로 아래) | 01-01 | [Knative Serving·불변 Revision과 트래픽 분할](knative/01-01.Knative%20Serving%C2%B7%EB%B6%88%EB%B3%80%20Revision%EA%B3%BC%20%ED%8A%B8%EB%9E%98%ED%94%BD%20%EB%B6%84%ED%95%A0.md) |
| knative | (바로 아래) | 01-02 | [KPA 오토스케일링·Scale-to-Zero와 Activator 경로](knative/01-02.KPA%20%EC%98%A4%ED%86%A0%EC%8A%A4%EC%BC%80%EC%9D%BC%EB%A7%81%C2%B7Scale-to-Zero%EC%99%80%20Activator%20%EA%B2%BD%EB%A1%9C.md) |
| knative | (바로 아래) | 02-01 | [Knative Eventing·CloudEvents와 Source·Broker·Trigger](knative/02-01.Knative%20Eventing%C2%B7CloudEvents%EC%99%80%20Source%C2%B7Broker%C2%B7Trigger.md) |
| knative | (바로 아래) | 02-02 | [Eventing 전달 보장·백오프 재시도와 DeadLetterSink](knative/02-02.Eventing%20%EC%A0%84%EB%8B%AC%20%EB%B3%B4%EC%9E%A5%C2%B7%EB%B0%B1%EC%98%A4%ED%94%84%20%EC%9E%AC%EC%8B%9C%EB%8F%84%EC%99%80%20DeadLetterSink.md) |
| chaos-mesh | (바로 아래) | 01-01 | [Chaos Mesh 아키텍처·장애 주입·가드레일](chaos-mesh/01-01.Chaos%20Mesh%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98%C2%B7%EC%9E%A5%EC%95%A0%20%EC%A3%BC%EC%9E%85%C2%B7%EA%B0%80%EB%93%9C%EB%A0%88%EC%9D%BC.md) |
| docker | (바로 아래) | 01-01 | [Docker 디스크 점유 구조와 볼륨·로그·캐시 정리](docker/01-01.Docker%20%EB%94%94%EC%8A%A4%ED%81%AC%20%EC%A0%90%EC%9C%A0%20%EA%B5%AC%EC%A1%B0%EC%99%80%20%EB%B3%BC%EB%A5%A8%C2%B7%EB%A1%9C%EA%B7%B8%C2%B7%EC%BA%90%EC%8B%9C%20%EC%A0%95%EB%A6%AC.md) |

### public-cloud — 공통 개념 축

AWS 를 먼저 쓰되 GCP(BigQuery·Cloud Composer 등)와 Azure 도 같은 폴더에 둡니다. 공급자별 폴더 없이 `01`~`05` 장(신원·네트워크·데이터/DR·비용·관측/자동화)으로 묶습니다.

- 현재 01~04장 본문 6편이 작성되어 있습니다. 후속 후보와 8개 `*-keywords.md` 판정표는 [`public-cloud/README.md`](public-cloud/README.md) 가 맡습니다.
- 멀티 VPC·TGW·PrivateLink·Direct Connect 설정은 `02` 장이 맡습니다. 일반 네트워크 원리는 [02_os/docs/network/](../../02_os/docs/network/README.md) 가 맡습니다.
- 인증 심사에 낼 증적을 정하는 일은 [07_devops 의 `docs/governance/`](../../07_devops/docs/governance/README.md) 가 맡습니다.



## 예정 주제 — 클라우드·장애 실험

> 예정했던 항목은 모두 첫 편을 마쳤습니다. 새 폴더는 첫 문서를 쓸 때 만듭니다.

첫 문서를 쓸 때 위 「폴더 규칙」 표와 「문서 목록」 에 줄을 더합니다. `chaos-mesh/`·`keda/`·`karpenter/` 는 앞서 옮겼습니다. `knative/`·`cilium/` 도 첫 편을 마쳐 위 표와 목록에 올렸습니다.

- `istio/` 장애 주입 — [03-03 장애 주입·서킷 브레이커 검증](istio/03-03.%EC%9E%A5%EC%95%A0%20%EC%A3%BC%EC%9E%85%C2%B7%EC%84%9C%ED%82%B7%20%EB%B8%8C%EB%A0%88%EC%9D%B4%EC%BB%A4%20%EA%B2%80%EC%A6%9D.md) 으로 옮겼습니다.
- `knative/` 서버리스 실행 모델 — HTTP 동시 요청 push 기반 KPA 와 불변 `Revision` L7 트래픽 분할을 다룹니다.
  - `Activator`·`Queue-Proxy`·`Autoscaler` 기반 `scale-to-zero` 는 Serving 에 있습니다.
  - CloudEvents 브로커·트리거는 Eventing 에 있습니다.
  - 외부 메트릭 pull 방식인 [`keda/`](keda/README.md) 와 구분됩니다.
  - 기본 원리·비교는 `Kubernetes Patterns` 3·29장 정독 노트에 먼저 정리되어 있습니다.

오토스케일은 `autoscaling/` 주제 폴더로 묶지 않고 제품 폴더를 따릅니다. HPA 는 쿠버네티스 기본 기능이라 [kubernetes/](kubernetes/README.md) 쪽에 둡니다. 부하 테스트와 자동 롤백 실습은 [07_devops](../../07_devops/README.md) 가 맡습니다.



## 관련 문서

> 이 폴더가 딛고 서거나 이어지는 이웃입니다.

- [08_cloud MOC](../README.md) — 대분류 지도
- [kubernetes 아카이브](../../_archive/08_cloud/kubernetes/README.md) — 데브툴스 운영(Jenkins·SonarQube·Harbor) 3편 아카이브
- [book/](../book/) — 책 정독 노트. 공통 개념 정본은 이 폴더가 맡고, 책 고유의 흐름과 심화 사례를 링크합니다
