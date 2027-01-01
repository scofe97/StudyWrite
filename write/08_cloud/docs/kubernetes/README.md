---
title: 08_cloud/docs/kubernetes — 쿠버네티스 공식문서 정독
tags: [moc, kubernetes, official-docs]
status: final
related:
  - ../README.md
  - ../../README.md
  - ../cmd/README.md
  - ../../../_archive/08_cloud/kubernetes/README.md
updated: 2027-01-01
---

# 쿠버네티스 공식문서 정독

---

> k8s 공통 개념의 정본입니다. 책 노트는 흐름과 심화 근거로 링크합니다.

## 체계

> 묶음 폴더 안을 장 번호로 나눕니다. 장마다 다루는 주제를 적고, 아직 쓰지 않은 후보는 번호 없이 아래에 둡니다.

읽는 순서는 묶음 안에서 장 번호, 장 안에서 절 번호입니다. 묶음 사이의 순서는 정하지 않습니다. 후보는 실제 문서를 쓸 때 장·절 번호를 붙이며, 4편 이하 묶음은 별도 주제가 여럿 모이기 전까지 01장에 이어 붙입니다.

### 아키텍처 (`architecture/`)

- 01 — 노드: [kubelet](architecture/01-01.kubelet%20%EA%B8%B0%EC%B4%88.md) 이 읽고 말을 거는 곳, 노드의 [클러스터 소속](architecture/01-02.%EB%85%B8%EB%93%9C%C2%B7%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0%20%EC%86%8C%EC%86%8D.md)
  - 후보 · 우선순위 하 · [Leases](https://kubernetes.io/docs/concepts/architecture/leases/)
- 02 — 파드 실행 바닥: [런타임 인터페이스와 crictl](architecture/02-01.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EB%9F%B0%ED%83%80%EC%9E%84%20%EC%9D%B8%ED%84%B0%ED%8E%98%EC%9D%B4%EC%8A%A4%C2%B7crictl.md), [파드 샌드박스](architecture/02-02.pause%20%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%C2%B7Pod%20%EC%83%8C%EB%93%9C%EB%B0%95%EC%8A%A4.md), [이미지 pull 과 폐쇄망 반입](architecture/02-03.%EC%9D%B4%EB%AF%B8%EC%A7%80%20pull%C2%B7%ED%8F%90%EC%87%84%EB%A7%9D%20%EB%B0%98%EC%9E%85.md), [Wasm 워크로드 런타임](architecture/02-04.RuntimeClass%C2%B7runwasi%C2%B7SpinKube%20Wasm%20%EB%9F%B0%ED%83%80%EC%9E%84.md)
  - 후보 · 우선순위 미정 · `About cgroup v2`
- 03 — 컨트롤 루프와 확장: [컨트롤 루프·SSA·Kubebuilder Operator 패턴](architecture/03-01.%EC%BB%A8%ED%8A%B8%EB%A1%A4%20%EB%A3%A8%ED%94%84%C2%B7SSA%C2%B7Kubebuilder%20Operator%20%ED%8C%A8%ED%84%B4.md) — 선언형 조정 루프, Server-Side Apply, Kubebuilder·controller-runtime·Finalizer
  - 경계: 확장 인터페이스는 도메인별로 나눕니다(CRI 이 폴더 · CNI `networking/` · CSI `storage/` · CRD `api/`)
  - 후보 · 우선순위 하 · [Kubernetes Self-Healing](https://kubernetes.io/docs/concepts/architecture/self-healing/)
  - 후보 · 우선순위 미정 · `Controllers` · `Garbage Collection` · `Cloud Controller Manager`

### 스케줄링·축출 (`scheduling/`)

- 01 — 노드 압박 축출: [노드 압박 축출과 디스크 관리](scheduling/01-01.%EB%85%B8%EB%93%9C%20%EC%95%95%EB%B0%95%20%EC%B6%95%EC%B6%9C%C2%B7%EB%94%94%EC%8A%A4%ED%81%AC%20%EA%B4%80%EB%A6%AC.md)
  - 후보 · 우선순위 미정 · `API-initiated Eviction`
- 02 — GPU 노드: [GPU 노드와 파드 할당](scheduling/02-01.GPU%20%EB%85%B8%EB%93%9C%C2%B7Device%20Plugin%C2%B7Container%20Toolkit.md) — Device Plugin·Container Toolkit·GPU Operator·DRA·GPU 공유와 커널 경계
- 03 — 작업 큐와 Gang 스케줄링: [Kueue·Gang Scheduling·TAS 작업 큐](scheduling/03-01.Kueue%C2%B7Gang%20Scheduling%C2%B7TAS%20%EC%9E%91%EC%97%85%20%ED%81%90.md)
- 후보 — 스케줄러와 배치 제약
  - 후보 · 우선순위 하 · [Scheduling Framework](https://kubernetes.io/docs/concepts/scheduling-eviction/scheduling-framework/)
  - 후보 · 우선순위 미정 · `Kubernetes Scheduler` · `Pod Priority and Preemption`
  - 후보 · 우선순위 미정 · `Assigning Pods to Nodes` · `Taints and Tolerations`
  - 후보 · 우선순위 미정 · `Pod Topology Spread Constraints`
- 후보 — 장치 자원과 노드 확장
  - 후보 · 우선순위 하 · [Dynamic Resource Allocation](https://kubernetes.io/docs/concepts/scheduling-eviction/dynamic-resource-allocation/)
  - 후보 · 우선순위 미정 · `Node Autoscaling` (Cluster Autoscaler · Karpenter 는 별도 제품 폴더 예정)

### 클러스터 운영 (`operations/`)

- 01 — 설치와 노드 수명: [설치 전 점검](operations/01-01.%EC%84%A4%EC%B9%98%20%EC%A0%84%20%EC%84%9C%EB%B2%84%20%EC%A0%90%EA%B2%80.md), [노드 추가·제거](operations/01-02.%EB%85%B8%EB%93%9C%20%EC%B6%94%EA%B0%80%C2%B7%EC%A0%9C%EA%B1%B0.md), [NotReady 장애 복구](operations/01-03.%EB%85%B8%EB%93%9C%20NotReady%C2%B7%EC%9E%A5%EC%95%A0%20%EB%B3%B5%EA%B5%AC.md), [클러스터 사양 산정](operations/01-04.%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0%20%EC%82%AC%EC%96%91%20%EC%82%B0%EC%A0%95.md), [API 서버 HA·로드밸런서](operations/01-05.API%20%EC%84%9C%EB%B2%84%20HA%C2%B7%EB%A1%9C%EB%93%9C%EB%B0%B8%EB%9F%B0%EC%84%9C.md)
  - 후보 · 우선순위 상 · [Creating a cluster with kubeadm](https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/create-cluster-kubeadm/)
  - 후보 · 우선순위 하 · [Node Shutdowns](https://kubernetes.io/docs/concepts/cluster-administration/node-shutdown/)
  - 후보 · 우선순위 상 · `Installing Kubernetes with Kubespray` (kubernetes-sigs/kubespray) (작성 예정)
    - Ansible 로 설치 자동화
    - 인벤토리로 HA 클러스터를 세우는 절차와 kubeadm 과의 차이
  - 후보 · 우선순위 미정 · `폐쇄망 설치·업그레이드` — 반입 → 설치 → 업그레이드 → 장애 진단을 잇는 길잡이
    - 이미지 반입은 [이미지 pull·폐쇄망 반입](architecture/02-03.%EC%9D%B4%EB%AF%B8%EC%A7%80%20pull%C2%B7%ED%8F%90%EC%87%84%EB%A7%9D%20%EB%B0%98%EC%9E%85.md) 에 링크하고 명령을 다시 쓰지 않습니다
    - OS 패키지 미러(`createrepo` 등)는 [리눅스 명령어 시트](../../../02_os/docs/cmd/README.md) 의 pkg 후보가 맡습니다
    - RKE2 에어갭 tarball, 오프라인 Python(`pip`/wheelhouse) 패키지 미러, 사설 NTP(chrony 서버) 구성을 함께 다룹니다
  - 후보 · 우선순위 하 · 로컬 K8s 클러스터 — kind·k3s·개발 루프 ([k8s-keywords.md](../../k8s-keywords.md) 5단계)
- 02 — etcd 와 업그레이드: [etcd 헬스와 유지보수](operations/02-01.etcd%20%ED%97%AC%EC%8A%A4%C2%B7%EC%9C%A0%EC%A7%80%EB%B3%B4%EC%88%98.md), [클러스터 업그레이드와 백업·복구](operations/02-02.%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0%20%EC%97%85%EA%B7%B8%EB%A0%88%EC%9D%B4%EB%93%9C%C2%B7ETCD%20%EB%B0%B1%EC%97%85%C2%B7%EB%B3%B5%EA%B5%AC.md), [Velero 백업과 볼륨 데이터 이동](operations/02-03.Velero%20%EB%B0%B1%EC%97%85%EA%B3%BC%20%EB%B3%BC%EB%A5%A8%20%EB%8D%B0%EC%9D%B4%ED%84%B0%20%EC%9D%B4%EB%8F%99.md)
- 03 — 관측과 진단: [모니터링 개요와 트러블슈팅 루틴](operations/03-01.%EB%AA%A8%EB%8B%88%ED%84%B0%EB%A7%81%20%EA%B0%9C%EC%9A%94%C2%B7%ED%8A%B8%EB%9F%AC%EB%B8%94%EC%8A%88%ED%8C%85%20%EB%A3%A8%ED%8B%B4.md), [자원 모니터링 파이프라인](operations/03-02.%EC%9E%90%EC%9B%90%20%EB%AA%A8%EB%8B%88%ED%84%B0%EB%A7%81%20%ED%8C%8C%EC%9D%B4%ED%94%84%EB%9D%BC%EC%9D%B8.md), [kubectl debug·ephemeral container·볼륨 attach 장애 진단](operations/03-03.kubectl%20debug%C2%B7ephemeral%20container%C2%B7%EB%B3%BC%EB%A5%A8%20attach%20%EC%9E%A5%EC%95%A0%20%EC%A7%84%EB%8B%A8.md), [static pod 컨트롤 플레인 장애 진단과 복구](operations/03-04.static%20pod%20%EC%BB%A8%ED%8A%B8%EB%A1%A4%20%ED%94%8C%EB%A0%88%EC%9D%B8%20%EC%9E%A5%EC%95%A0%20%EC%A7%84%EB%8B%A8%EA%B3%BC%20%EB%B3%B5%EA%B5%AC.md), [API 서버 무응답 진단·APF](operations/03-05.API%20%EC%84%9C%EB%B2%84%20%EB%AC%B4%EC%9D%91%EB%8B%B5%20%EC%A7%84%EB%8B%A8%C2%B7APF.md), [컨테이너 로그·kubelet 로그 회전](operations/03-06.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%EB%A1%9C%EA%B7%B8%C2%B7kubelet%20%EB%A1%9C%EA%B7%B8%20%ED%9A%8C%EC%A0%84.md)
  - 후보 · 우선순위 하 · [System Logs](https://kubernetes.io/docs/concepts/cluster-administration/system-logs/)
  - 후보 · 우선순위 미정 · `Observability` · `Metrics For Kubernetes System Components`
  - 후보 · 우선순위 미정 · `metrics-server` (kubernetes-sigs/metrics-server)
    - HPA·`kubectl top` 이 읽는 지표
- 04 — 멀티 클러스터 관리: [멀티 클러스터 관리·Rancher·K9s·프록시 접근과 GitOps 전환](operations/04-01.%EB%A9%80%ED%8B%B0%20%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0%20%EA%B4%80%EB%A6%AC%C2%B7Rancher%C2%B7K9s%C2%B7%ED%94%84%EB%A1%9D%EC%8B%9C%20%EC%A0%91%EA%B7%BC%EA%B3%BC%20GitOps%20%EC%A0%84%ED%99%98.md) — 네 계층 비교, 프록시·ACE 경로, GitOps 전환
  - 세 모델 분류는 [멀티클러스터 세 모델](../../book/kubernetes-up-and-running/21-01.Multicluster%20%E2%80%94%20%EB%8A%98%EB%A6%AC%EA%B8%B0%20%EC%A0%84%EC%97%90%20%EA%B0%96%EC%B6%9C%20%EA%B2%83%EA%B3%BC%20%EB%8A%98%EB%A6%B0%20%EB%92%A4%20%EA%B0%88%EB%A6%AC%EB%8A%94%20%EC%84%B8%20%EB%AA%A8%EB%8D%B8.md) 가 정본이라 여기서는 관리 도구 비교와 접근·전환 흐름만 다룹니다
- 05 — 배포 모델 선택: [관리형 K8s 대 자체 운영 선택 기준](operations/05-01.%EA%B4%80%EB%A6%AC%ED%98%95%20K8s%20%EB%8C%80%20%EC%9E%90%EC%B2%B4%20%EC%9A%B4%EC%98%81%20%EC%84%A0%ED%83%9D%20%EA%B8%B0%EC%A4%80.md)

### API (`api/`)

- 01 — 접속과 인증: [kubeconfig 와 여러 클러스터](api/01-01.kubeconfig%C2%B7%EC%97%AC%EB%9F%AC%20%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0%20%EC%A0%91%EA%B7%BC.md)
  - 경계: 클러스터 PKI·워크로드 신원·인가·파드 보안은 `security/` 가 맡습니다
- 02 — 조회와 출력: [kubectl 출력 형식](api/02-01.kubectl%20%EC%B6%9C%EB%A0%A5%20%ED%98%95%EC%8B%9D.md), [JSONPath 고급 조회](api/02-02.JSONPath%C2%B7kubectl%20%EA%B3%A0%EA%B8%89%20%EC%A1%B0%ED%9A%8C.md), [Pod STATUS 열 계산](api/02-03.Pod%20STATUS%20%EC%97%B4%20%EA%B3%84%EC%82%B0.md)
  - 경계: 이 장은 출력·조회 메커니즘 원리를 다루며, `kubectl` 명령·옵션 시트는 [클라우드 명령어 시트](../cmd/README.md#k8s--클러스터-조작) 가 맡습니다
- 03 — API 서버 상태: [헬스 엔드포인트](api/03-01.API%20%EC%84%9C%EB%B2%84%20%ED%97%AC%EC%8A%A4%20%EC%97%94%EB%93%9C%ED%8F%AC%EC%9D%B8%ED%8A%B8.md)
- 04 — API 감시와 Informer: [List-Watch·Informer·resourceVersion과 410 Gone](api/04-01.List-Watch%C2%B7Informer%C2%B7resourceVersion%EA%B3%BC%20410%20Gone.md)
- 05 — API 수명주기와 Deprecation: [API 그룹과 버전 수명주기·Deprecation 정책](api/05-01.API%20%EA%B7%B8%EB%A3%B9%EA%B3%BC%20%EB%B2%84%EC%A0%84%20%EC%88%98%EB%AA%85%EC%A3%BC%EA%B8%B0%C2%B7Deprecation%20%EC%A0%95%EC%B1%85.md)
  - Core·Named 경로, GVK·GVR, Storage·Hub 변환, Alpha·Beta·GA 폐기 유예와 탐지·이관
- 후보 — API 규약과 확장
  - 후보 · 우선순위 상 · [Kubernetes API Concepts](https://kubernetes.io/docs/reference/using-api/api-concepts/) — 페이지네이션·패치 규약 등 미포함 세부 절
  - 후보 · 우선순위 중 · [Custom Resources](https://kubernetes.io/docs/concepts/extend-kubernetes/api-extension/custom-resources/)
    - 근거 [Operator — CRD로 도메인 지식을 자동화하기](../../book/kubernetes-patterns/28-01.Operator%20%E2%80%94%20CRD%EB%A1%9C%20%EB%8F%84%EB%A9%94%EC%9D%B8%20%EC%A7%80%EC%8B%9D%EC%9D%84%20%EC%9E%90%EB%8F%99%ED%99%94%ED%95%98%EA%B8%B0.md) · [Extending Kubernetes — 어드미션·커스텀 리소스](../../book/kubernetes-up-and-running/17-01.Extending%20Kubernetes%20%E2%80%94%20%EC%96%B4%EB%93%9C%EB%AF%B8%EC%85%98%C2%B7%EC%BB%A4%EC%8A%A4%ED%85%80%20%EB%A6%AC%EC%86%8C%EC%8A%A4%EC%99%80%20%EC%9D%B8%EC%A6%9D%EC%84%9C%20%EC%97%86%EB%8A%94%20%EA%B2%80%EC%A6%9D%20%EB%9E%A9.md)
  - 후보 · 우선순위 미정 · `Client Libraries`

### 워크로드 (`workloads/`)

- 01 — 파드 수명과 갱신: [파드 템플릿 변경·재기동](workloads/01-01.%ED%8C%8C%EB%93%9C%20%ED%85%9C%ED%94%8C%EB%A6%BF%20%EB%B3%80%EA%B2%BD%C2%B7%EC%9E%AC%EA%B8%B0%EB%8F%99.md)
- 02 — 자원 한도와 장애 사례: [OOMKilled 사례](workloads/02-01.OOMKilled%20%EC%82%AC%EB%A1%80%20%E2%80%94%20Endowus%20Rebalance%20%EC%84%9C%EB%B9%84%EC%8A%A4.md), [Pod 종료 코드·Graceful Shutdown·비정상 종료 진단](workloads/02-02.Pod%20%EC%A2%85%EB%A3%8C%20%EC%BD%94%EB%93%9C%C2%B7Graceful%20Shutdown%C2%B7%EB%B9%84%EC%A0%95%EC%83%81%20%EC%A2%85%EB%A3%8C%20%EC%A7%84%EB%8B%A8.md)
- 03 — 수평 확장: [HorizontalPodAutoscaler·수평 확장과 VPA 경계](workloads/03-01.HorizontalPodAutoscaler%C2%B7%EC%88%98%ED%8F%89%20%ED%99%95%EC%9E%A5%EA%B3%BC%20VPA%20%EA%B2%BD%EA%B3%84.md) — 조정 루프·`behavior`·VPA·Argo CD 방어
- 후보 — 파드 종료와 교체
  - 후보 · 우선순위 하 · Completed 상태 Pod 가 남아 보이는데도 서비스가 Running 인 이유 — restartPolicy 와 Deployment·ReplicaSet 의 Pod 교체. Running 과 Ready 의 차이는 [Pod STATUS 열 계산](api/02-03.Pod%20STATUS%20%EC%97%B4%20%EA%B3%84%EC%82%B0.md#4-status-%EB%A7%8C-%EB%B3%B4%EA%B3%A0-%ED%8C%90%EB%8B%A8%ED%95%A0-%EC%88%98-%EC%97%86%EB%8A%94-%EA%B2%83) 가 정본입니다

### 네트워킹 (`networking/`)

- 01 — Service·Ingress 운영과 진단: [Ingress TLS 와 Secret 갱신](networking/01-01.Ingress%20TLS%C2%B7Secret%20%EA%B0%B1%EC%8B%A0.md), [Service·Ingress 접속 불가 진단](networking/01-02.Service%C2%B7Ingress%20%EC%A0%91%EC%86%8D%20%EB%B6%88%EA%B0%80%20%EC%A7%84%EB%8B%A8.md), [cert-manager·Private CA·갱신·충돌](networking/01-03.cert-manager%C2%B7Private%20CA%C2%B7%EA%B0%B1%EC%8B%A0%C2%B7%EC%B6%A9%EB%8F%8C.md), [앱·Ingress·Mesh mTLS 비교](networking/01-04.%EC%95%B1%C2%B7Ingress%C2%B7Mesh%20mTLS%20%EB%B9%84%EA%B5%90.md)
- 02 — CNI 와 가상화 네트워크: [포트 보안·CNI 오버레이 선택](networking/02-01.%ED%8F%AC%ED%8A%B8%20%EB%B3%B4%EC%95%88%C2%B7CNI%20%EC%98%A4%EB%B2%84%EB%A0%88%EC%9D%B4%20%EC%84%A0%ED%83%9D.md) — 포트 보안 차단 원리, 해결 세 갈래, Calico 오버레이·BGP 와 MTU 계산, [클러스터 망 분리와 API 서버 주소 변경](networking/02-02.%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0%20%EB%A7%9D%20%EB%B6%84%EB%A6%AC%EC%99%80%20API%20%EC%84%9C%EB%B2%84%20%EC%A3%BC%EC%86%8C%20%EB%B3%80%EA%B2%BD.md) — 관리·서비스·스토리지 NIC 분리, Octavia API LB, 운영 중 API 주소 변경
- 03 — Ingress 이전과 외부 연결: [Ingress·Istio·Gateway API 전환](networking/03-01.Ingress%C2%B7Istio%C2%B7Gateway%20API%20%EC%A0%84%ED%99%98.md) — NGINX 어노테이션 1:1 매핑, 라우트·인증 정책 이관, 병행 LB 무중단 전환, [Gateway API 데이터플레인 관측·메트릭](networking/03-02.Gateway%20API%20%EB%8D%B0%EC%9D%B4%ED%84%B0%ED%94%8C%EB%A0%88%EC%9D%B8%20%EA%B4%80%EC%B8%A1%C2%B7%EB%A9%94%ED%8A%B8%EB%A6%AD.md) — 5대 구현체 메트릭 엔드포인트, 설정 거부·인증서 만료 감지, 카디널리티 억제
  - 후보 · 우선순위 중 · selector 없는 Service 와 EndpointSlice 로 클러스터 밖 VM 을 Ingress 뒤에 두기
  - 후보 · 우선순위 중 · MetalLB·온프레미스 LoadBalancer L2·BGP (Cilium L2/BGP 와의 선택 기준 포함)
- 04 — 트래픽 분할과 NetworkPolicy: [NetworkPolicy 트래픽 분할과 CNI 강제](networking/04-01.NetworkPolicy%20%ED%8A%B8%EB%9E%98%ED%94%BD%20%EB%B6%84%ED%95%A0%EA%B3%BC%20CNI%20%EA%B0%95%EC%A0%9C.md) — 기본 거부·DNS 예외·셀렉터 AND/OR·상위 L7 보완
- 05 — CoreDNS와 DNS 디버깅: [CoreDNS 운영과 DNS 디버깅](networking/05-01.CoreDNS%20%EC%9A%B4%EC%98%81%EA%B3%BC%20DNS%20%EB%94%94%EB%B2%84%EA%B9%85.md)
- 후보 — CNI
  - 후보 · 우선순위 상 · [Network Plugins](https://kubernetes.io/docs/concepts/extend-kubernetes/compute-storage-net/network-plugins/)
    - 근거 [CNI와 kube-proxy — Pod 네트워크의 배선공과 로드밸런서](../../book/networking-and-kubernetes/04-02.CNI%EC%99%80%20kube-proxy.md) · [쿠버네티스 CNI 깊게 공부하는 순서](../../../99_ETC/2026-11-24_%EC%BF%A0%EB%B2%84%EB%84%A4%ED%8B%B0%EC%8A%A4%20CNI%20%EA%B9%8A%EA%B2%8C%20%EA%B3%B5%EB%B6%80%ED%95%98%EB%8A%94%20%EC%88%9C%EC%84%9C.md)

### 스토리지 (`storage/`)

- 01 — PVC 수명과 장애: [NFS CSI 와 PVC 수명](storage/01-01.NFS%20CSI%C2%B7PVC%20%EC%88%98%EB%AA%85%C2%B7%EB%B6%88%EB%B3%80%EC%84%B1.md)(삭제 정책·PVC 불변성·NFS v3/v4 권한·Retain 정리·MinIO 아카이빙·복구), [PVC 장애 진단](storage/01-02.PVC%20%EC%9E%A5%EC%95%A0%20%EC%A7%84%EB%8B%A8.md), [CSI 드라이버 교체와 기존 PV 데이터 이전](storage/01-03.CSI%20%EB%93%9C%EB%9D%BC%EC%9D%B4%EB%B2%84%20%EA%B5%90%EC%B2%B4%EC%99%80%20%EA%B8%B0%EC%A1%B4%20PV%20%EB%8D%B0%EC%9D%B4%ED%84%B0%20%EC%9D%B4%EC%A0%84.md), [VolumeSnapshot·스냅샷 복원·PVC 복제](storage/01-04.VolumeSnapshot%C2%B7%EC%8A%A4%EB%83%85%EC%83%B7%20%EB%B3%B5%EC%9B%90%C2%B7PVC%20%EB%B3%B5%EC%A0%9C.md)
- 02 — CSI 아키텍처: [CSI 아키텍처·CSIDriver·VolumeAttachment](storage/02-01.CSI%20%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98%C2%B7CSIDriver%C2%B7VolumeAttachment.md) — Out-of-tree CSI gRPC 3서비스·사이드카 5종, CSIDriver attachRequired·VolumeAttachment 체인, 블록·NFS CSI RWO 경계
  - 후보 · 우선순위 미정 · `csi-driver-nfs` (kubernetes-csi/csi-driver-nfs)
    - NFS 서버를 StorageClass 로 동적 프로비저닝하는 드라이버
- 후보 — 분산 스토리지
  - 후보 · 우선순위 미정 · `Rook-Ceph` ([k8s-keywords.md](../../k8s-keywords.md) 스토리지 행)
    - Ceph 의 블록(RBD)·파일(CephFS)·오브젝트(RGW) 세 인터페이스와 각각의 CSI 드라이버, Rook Operator 가 MON·OSD 를 파드로 띄우는 구조, OSD 저장 백엔드 BlueStore
    - OpenStack 의 Cinder·Glance·Nova 가 같은 RBD 풀을 백엔드로 쓰는 연동

### 보안 (`security/`)

- 01 — 신원·인가: [TLS 와 API 접근 보안](security/01-01.TLS%C2%B7API%20%EC%A0%91%EA%B7%BC%20%EB%B3%B4%EC%95%88.md), [ServiceAccount·워크로드 신원·RBAC](security/01-02.ServiceAccount%C2%B7%EC%9B%8C%ED%81%AC%EB%A1%9C%EB%93%9C%20%EC%8B%A0%EC%9B%90%C2%B7RBAC.md), [관리형 K8s 컨트롤 플레인 접근·사람 IAM·RBAC 매핑](security/01-03.%EA%B4%80%EB%A6%AC%ED%98%95%20K8s%20%EC%BB%A8%ED%8A%B8%EB%A1%A4%20%ED%94%8C%EB%A0%88%EC%9D%B8%20%EC%A0%91%EA%B7%BC%C2%B7%EC%82%AC%EB%9E%8C%20IAM%C2%B7RBAC%20%EB%A7%A4%ED%95%91.md)
  - 후보: OIDC 사용자 인증·Dex ([k8s-keywords.md](../../k8s-keywords.md) 5단계)
- 02 — 파드 보안: [PodSecurity·securityContext·PSA](security/02-01.PodSecurity%C2%B7securityContext%C2%B7PSA.md)
- 03 — 정책 강제: [Kyverno·Admission 파이프라인과 정책 강제](security/03-01.Kyverno%C2%B7Admission%20%ED%8C%8C%EC%9D%B4%ED%94%84%EB%9D%BC%EC%9D%B8%EA%B3%BC%20%EC%A0%95%EC%B1%85%20%EA%B0%95%EC%A0%9C.md) — `ValidatingAdmissionPolicy`(CEL)·Kyverno·Gatekeeper 정책 엔진 비교
- 04 — 비밀·암호화: [etcd 접근 통제·EncryptionConfiguration·무중단 키 회전](security/04-01.etcd%20%EC%A0%91%EA%B7%BC%20%ED%86%B5%EC%A0%9C%C2%B7EncryptionConfiguration%C2%B7%EB%AC%B4%EC%A4%91%EB%8B%A8%20%ED%82%A4%20%ED%9A%8C%EC%A0%84.md)
  - 후보: External Secrets Operator(ESO)
- 05 — 감사·포렌식·점검: [Audit Policy·감사 로그와 프록시·IAM 추적 경계](security/05-01.Audit%20Policy%C2%B7%EA%B0%90%EC%82%AC%20%EB%A1%9C%EA%B7%B8%EC%99%80%20%ED%94%84%EB%A1%9D%EC%8B%9C%C2%B7IAM%20%EC%B6%94%EC%A0%81%20%EA%B2%BD%EA%B3%84.md), [컨테이너 포렌식 체크포인팅과 Kubelet Checkpoint API](security/05-02.%EC%BB%A8%ED%85%8C%EC%9D%B4%EB%84%88%20%ED%8F%AC%EB%A0%8C%EC%8B%9D%20%EC%B2%B4%ED%81%AC%ED%8F%AC%EC%9D%B8%ED%8C%85%EA%B3%BC%20Kubelet%20Checkpoint%20API.md), [침해 흔적 헌팅·초동 격리·증거 보존](security/05-03.%EC%B9%A8%ED%95%B4%20%ED%9D%94%EC%A0%81%20%ED%97%8C%ED%8C%85%C2%B7%EC%B4%88%EB%8F%99%20%EA%B2%A9%EB%A6%AC%C2%B7%EC%A6%9D%EA%B1%B0%20%EB%B3%B4%EC%A1%B4.md), [보안 현황 전수 감사·망분리 클러스터 경계](security/05-04.%EB%B3%B4%EC%95%88%20%ED%98%84%ED%99%A9%20%EC%A0%84%EC%88%98%20%EA%B0%90%EC%82%AC%C2%B7%EB%A7%9D%EB%B6%84%EB%A6%AC%20%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0%20%EA%B2%BD%EA%B3%84.md)
  - 후보: CIS Benchmark
- 06 — 위협 모델링: [STRIDE 기반 Kubernetes 위협 모델링](security/06-01.STRIDE%20%EA%B8%B0%EB%B0%98%20Kubernetes%20%EC%9C%84%ED%98%91%20%EB%AA%A8%EB%8D%B8%EB%A7%81.md) — 5대 신뢰 경계, STRIDE 6축 공격 연쇄, 4층 보완 통제와 잔여 위험 판정



## 보강 후보

> troubleshooting 사례를 정리하다 나왔지만 이 폴더에 아직 설명이 없는 개념입니다. 문서를 쓰면 행을 지우고 사례 쪽에서 그 문서로 링크합니다.

| 개념 | 나온 사례 | 들어갈 자리 | 상태 |
|---|---|---|---|
| kube-proxy 규칙 동기화 — 재시작 직후 첫 적용과 Service 수 | [저절로 풀리지 않는 일부 Pod 의 DNS 타임아웃](../../../troubleshooting/02_os/2026-09-22_%EC%A0%80%EC%A0%88%EB%A1%9C%20%ED%92%80%EB%A6%AC%EC%A7%80%20%EC%95%8A%EB%8A%94%20%EC%9D%BC%EB%B6%80%20Pod%20%EC%9D%98%20DNS%20%ED%83%80%EC%9E%84%EC%95%84%EC%9B%83.md) | `networking/` (kube-proxy 동기화) | 일부 — 재시작 직후 첫 규칙 적용이 Service 캐시가 차기 전에 도는 틈, `minSyncPeriod` 는 각주뿐 |
| GKE alias IP 노드당 Pod 대역 크기가 노드 수 상한을 정함(문서 최대치≠실제 상한) | [절반만 뜨고 멈춘 배포](../../../troubleshooting/02_os/2026-09-09_%EC%A0%88%EB%B0%98%EB%A7%8C%20%EB%9C%A8%EA%B3%A0%20%EB%A9%88%EC%B6%98%20%EB%B0%B0%ED%8F%AC.md) | `networking/` (클러스터 주소 계획) | 일부 — 노드당 CIDR 크기 → 노드 수 상한 계산 |
| Cluster Autoscaler 는 확장 실패 이유를 ConfigMap(status)에 남김 | [절반만 뜨고 멈춘 배포](../../../troubleshooting/02_os/2026-09-09_%EC%A0%88%EB%B0%98%EB%A7%8C%20%EB%9C%A8%EA%B3%A0%20%EB%A9%88%EC%B6%98%20%EB%B0%B0%ED%8F%AC.md) | `scheduling/` (Cluster Autoscaler) | 일부 — status ConfigMap 에서 확장 실패 사유를 읽는 법(`29-01` 은 ConfigMap 이름과 한 문장뿐) |
| BGP 경로 반사기와 풀메시 — 세션 수가 노드 수의 제곱, 반사기를 라벨로 고름 | [업그레이드 2분 뒤 멈춘 클러스터](../../../troubleshooting/08_cloud/2026-09-14_%EC%97%85%EA%B7%B8%EB%A0%88%EC%9D%B4%EB%93%9C%202%EB%B6%84%20%EB%92%A4%20%EB%A9%88%EC%B6%98%20%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0.md) | `networking/` (BGP 경로 반사기) | 일부 — 반사기·`routeReflectorClusterID`, BGPPeer 의 노드 셀렉터 |
| 라벨 셀렉터는 링크가 아니라 질의이며 빈 집합은 에러가 아님 | [업그레이드 2분 뒤 멈춘 클러스터](../../../troubleshooting/08_cloud/2026-09-14_%EC%97%85%EA%B7%B8%EB%A0%88%EC%9D%B4%EB%93%9C%202%EB%B6%84%20%EB%92%A4%20%EB%A9%88%EC%B6%98%20%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0.md) | `api/` 또는 `workloads/` (라벨·셀렉터) | 일부 — 빈 결과가 경고 없이 정상 처리됨 |
| kubeadm 이 버전 업그레이드에서 노드 라벨을 바꿈(master → control-plane, 1.24) | [업그레이드 2분 뒤 멈춘 클러스터](../../../troubleshooting/08_cloud/2026-09-14_%EC%97%85%EA%B7%B8%EB%A0%88%EC%9D%B4%EB%93%9C%202%EB%B6%84%20%EB%92%A4%20%EB%A9%88%EC%B6%98%20%ED%81%B4%EB%9F%AC%EC%8A%A4%ED%84%B0.md) | `operations/02-02` 보강 (노드 라벨·테인트 변경 절) | 없음 |
| Service 셀렉터는 즉시 바뀌고 Pod 라벨은 롤아웃 속도로 바뀜 — 새 판에만 있는 라벨이 셀렉터에 새면 트래픽이 갱신된 Pod 로 쏠림 | [롤아웃 중 일부 Pod 에만 몰린 쓰기](../../../troubleshooting/08_cloud/2026-09-22_%EB%A1%A4%EC%95%84%EC%9B%83%20%EC%A4%91%20%EC%9D%BC%EB%B6%80%20Pod%20%EC%97%90%EB%A7%8C%20%EB%AA%B0%EB%A6%B0%20%EC%93%B0%EA%B8%B0.md) | `networking/` 또는 `workloads/` (Service·Deployment 상호작용) | 일부 — 롤아웃 중 라벨 변경이 셀렉터에 미치는 영향 |



## 관련 문서

> 이 폴더가 딛고 서거나 이어지는 이웃입니다.

- [docs MOC](../README.md) — 제품별 폴더 규칙과 전체 문서 목록
- [08_cloud MOC](../../README.md) — 대분류 지도
- [클라우드 명령어 시트](../cmd/README.md) — `kubectl`·컨테이너 도구 옵션 조회용 시트
- [book/](../../book/) — 책 정독 노트. 공통 개념 정본은 이 폴더가 맡고, 책 고유의 흐름과 심화 사례를 링크합니다
- [kubernetes 아카이브](../../../_archive/08_cloud/kubernetes/README.md) — 데브툴스 운영(Jenkins·SonarQube·Harbor) 3편 아카이브
