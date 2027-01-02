# K8s 3VM→Istio→GitOps

> DevOps·SRE·인프라 역량 강화 단기 1순위 트랙으로 [상위 방향](../../goal.md)(변하지 않는 근본)을 4VM(초기 3VM → G2 확장) Kubernetes·Istio·GitOps 구축과 장애 시험에 적용한다.

## 일정

- **계획 기간**: 2026-12-22 ~ 2027-01-19 (28d)
- **실제 진행**: 2026-12-22 ~ 진행 중 (-)
- **보관 위치**: 완료 후 `write/_growth/tracks/completed/k8s-cluster-gitops/` 으로 이동



## 최종 목표

- 4VM(`bastion`·`master`·`worker-1`·`worker-2`, G1 초기 3VM → G2 확장) 위에 `kubeadm` 클러스터와 트래픽 3경로(NodePort·Istio·DNS)를 직접 세운다.
- GitOps/CI·CD 파이프라인을 end-to-end 로 구성하고 장애 주입·재부팅·`etcd` 복구까지 수행한다.
- "왜 API 주소를 IP 가 아닌 이름으로 잡았는가"와 "왜 Calico VXLAN 인가"에 실측 근거로 3분 안에 답한다.
- "왜 CI 는 Git 까지만 치고 배포는 Argo CD 가 맡는가"에 권한·드리프트 근거로 답한다.
- "사이드카 주입 뒤 왜 HTTP/1.0 헬스체크가 426 으로 떨어지는가"와 "롤링 배포 502·RWO Multi-Attach 방지" 질문에 실측으로 방어한다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1** | 2026-12-29 | 2026-12-28 | 설치 전 클러스터 프리플라이트 자동 점검으로 `vm.max_map_count`, `conntrack`·cgroup 설정, 노드 간 NTP/chrony 시각 오차로 생기는 JWT·kubelet 인증서 `not valid yet` 검증 실패를 사전 차단한다. GCP `k8s-cluster` 3VM(`pd-standard`) 위에 `kubeadm`·`containerd`·Calico VXLAN·`bastion` HAProxy(`:80`/`:8404`)·`bind9` Split DNS 를 직접 세운다. 워크로드 `requests`·Affinity·Taint 를 반영한 N-1 노드 장애 재스케줄링 용량 시뮬레이션으로 메모리 임계 초과 단일 장애점을 사전 적발한다. API 이름 고정(`api.*.internal:6443`)과 NodePort·HAProxy·`bind9` DNS 기본 경로 연결을 `curl`/패킷으로 검증하고 3분 구두 방어와 시나리오 발전 메모를 마친다. |
| **G2** | 2027-01-05 | 2027-01-01 | 앱·`Dockerfile`·매니페스트는 이전 실습 초안을 `k8s-practice-app`·`k8s-practice-manifest` 구조로 옮겨 출발점으로 쓰고 평문 비밀번호는 `Secret` 선주입으로 바꾼다. 앱 배포(`stable`·`canary`)와 무중단 교체(`readinessProbe`·`preStop`·PID 1 시그널 전달·롤링 `502` 재현/해소)를 실측한다. 프로세스가 `Running`/`Ready` 인데 실제 서빙 API 포트가 미개방(`EndpointSlice` 잔류 → 503/`Connection refused`·프록시별 502 포함)되는 가짜 `Ready` 를 재현하고 서빙 포트 `tcpSocket`/`httpGet` `readinessProbe` 로 차단한다. 프레임워크 `context-path` 뒤 헬스 엔드포인트 경로를 정합하고 초기 기동이 느린 워크로드는 `startupProbe` 선검증 뒤 Liveness·Readiness Probe 를 무중단 단계 활성화한다(실측은 포트가 열린 채 서빙 API 가 503 을 돌려주는 `FAKE_READY_MODE` 방식이며, 기존 두 probe 위 `startupProbe` 추가를 검증함. 포트 미개방의 `Connection refused`·프록시별 502 와 probe 단계 활성화 절차는 미실측). RWO `RollingUpdate` Multi-Attach 교착과 `StatefulSet` 무중단 설계를 깨뜨려 검증한다. 이때 블록 CSI(`attachRequired=true`) 대 NFS CSI(`false`) 차이로 검증 환경에서 교착이 가려지는 구조와 교착 시 `VolumeAttachment`·`kubectl rollout history` 조회를 실측한다(`kube-apiserver` 기본 1시간 `--event-ttl` 만료로 `Events: <none>` 이 되는 상태 재현만 미실측, Phase 4 구두 검증으로 다룬다). 구 파드 삭제 시 구 `ReplicaSet` 재생성 함정에서 `kubectl scale rs <구-RS> --replicas=0` 즉시 복구와 단일 RWO 워크로드의 `strategy.type: Recreate` 또는 `RollingUpdate`(`maxSurge: 0`)·`CronJob`(`concurrencyPolicy: Forbid`, `activeDeadlineSeconds`, Job 간 중첩만 차단·`suspend: true` 설정값 확인) 재발 방지 설계를 검증한다. 공유 `RWX` PVC(`Prune=false`·Writer/`readOnly: true` Reader 분리)를 구성하고 불변 `AccessModes` 변경 시 API 서버 거부(`kubectl apply --dry-run=server`, Argo CD `SyncError` 는 G4 도입 뒤 실측 예정) 원인을 규명한 뒤 3분 구두 방어와 시나리오 발전 메모를 마친다. |
| **G3** | 2027-01-12 | - | Istio `Gateway`·`VirtualService`(헤더→가중치)·`DestinationRule`(subset) 카나리를 세우고 `EnvoyFilter` 대신 `MeshConfig.extensionProviders`+`AuthorizationPolicy(CUSTOM)` 과 Kubernetes Gateway API(`HTTPRoute`)를 구성한다. 코어와 확장 서비스의 라우팅 충돌·덮어쓰기를 막는 Istio Root/Delegate `VirtualService` 계층 분리와 병합 제약을 검증한다. URL 경로 컨벤션 기반 Envoy HTTP 필터 체인에서 Lua 메서드 보존과 `ext_authz` 실행 순서도 실측한다. WebSocket `Upgrade`·ALPN `h2` vs `--http1.1`·Server-First(MariaDB) 간섭·`istiod` 업그레이드 시 `pilot.cni.enabled` 누락 지연 발현(`PodSecurity baseline` 거부)·HTTP/1.0 `426` 장애를 재현·해소한다. 이때 WebSocket 은 `Upgrade` 헤더 존재만으로 인증을 건너뛰는 무토큰 우회 위험을 전용 경로·`Origin`·일회성 티켓으로 차단 검증하고 Server-First 간섭은 `PERMISSIVE`·`DISABLE`·사이드카 제외 3조건별 Envoy 디버그 로그(`UF,URX` 대 `tls_inspector`)로 대조한다. NodePort·Istio Gateway·DNS 3경로 최종 대조를 마친 뒤 3분 구두 방어와 시나리오 발전 메모를 마친다. |
| **G4** | 2027-01-19 | - | 이전 실습 `Jenkinsfile`·매니페스트 초안을 검증하며 옮긴다. CI 는 `k8s-practice-app` `git push` → 변경 감지(`polling` 또는 `webhook`) → 단위 테스트 → Jenkins(`Kaniko`, 클러스터 권한 분리) 이미지 빌드·푸시까지 맡는다. 이어서 Argo CD Image Updater write-back 으로 `k8s-practice-manifest` 태그를 갱신해 Argo CD App-of-Apps 동기화로 잇는다. Image Updater 토큰 초기화 Job 의 셸 에러 전파(`set -e`)도 함께 점검한다. GitHub Actions 태그 PR 자동화는 중기 1 `cicd-iac-guardrails` 에서 확장한다. `createSecret: false` 선주입과 부트스트랩 스크립트(네임스페이스·`argocd.argoproj.io/secret-type: repository` 라벨 Secret·App-of-Apps 전 단계)의 `--dry-run=client` 대 `--dry-run=server` 무부작용·Admission 검증을 수행한다. 이때 `--dry-run=server` 는 네임스페이스를 만들지 않으므로 빈 클러스터에서는 네임스페이스·CRD 선행이 필요한 경계를 함께 확인한다. `charts/` 인라인 차트(`values.schema.json`)·PR `helm diff` 게이트와 CI 이중 발행(`DATE_TAG,latest`) 중 `latest` 배제·날짜 태그 필터링 기반 `alphabetical` 롤백 E2E 를 실측한다. 수작업 Helm 릴리스 인플레이스 인수(Takeover: `helm.releaseName` 고정·잔여 `sh.helm.release.v1.*` 정리)도 검증한다. 개별 Argo CD `Application` 들을 단일 `ApplicationSet` 으로 통합할 때 `preserveResourcesOnDeletion: true` 설정에도 발생하는 K8s Garbage Collector `ownerReferences` 연쇄 삭제(Cascade Deletion) 원리를 규명하고 무중단 소유권 이전 절차를 실측한다. 다중 릴리스 `Helmfile`(`needs` DAG) 배포 시 Istio 사이드카 주입 환경에서 `pre-upgrade` 훅 Job 의 `istio-proxy` 미종료 고착을 `KEP-753` Native Sidecar 종료 순서 대 사이드카 제외로 비교 해결한다. CI 가 `helm template` 결과의 443·TLS·CNI 값을 단언하는 데 더해 단순 문자열 검사 오탐 한계를 보완한 2단 Admission 게이트(`istio-sidecar-injector` `ConfigMap` `data.values` JSON 의 `pilot.cni.enabled` 파싱 + 테스트 파드 `kubectl apply --dry-run=server` Mutating/PSA 실검증)와 배포 뒤 스모크 요청으로 확인한다. `sync-wave` 가 다음 단계로 넘어가는 Health 조건과 가짜 Healthy 보완(`observedGeneration` 기반 Custom Health Check), `AppProject`·`SyncWindows` 제한을 깨뜨려 확인한다. 초기 구축·전환 깨뜨리기 실험으로 `server.insecure` HTTPS→HTTP 전환 시 잔존 `Secure` 쿠키 로그인 루프 해소, UI `DIRECTORY` 조작으로 고착된 `spec.source.directory`(`Kustomization:undefined`) 의 JSON Patch 제거·`hard` refresh 복구, Kustomize v5 `commonLabels` 불변 `Deployment.spec.selector` 충돌의 `labels`+`includeSelectors: false` 전환을 검증한다. `master`/`worker` 재부팅·`etcd` 백업/복구 장애 시험을 통과하고 3분 구두 방어와 시나리오 발전 메모를 마친다. |



## 학습 문서·자료

트랙의 모든 문서를 다 읽지 않는다. 단계별 필수 정본을 먼저 소화하고 선택 문서는 막히거나 심화·비교가 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본)

- **1단계 · 3VM `kubeadm`·Calico VXLAN·HAProxy·Split DNS (G1)**
  - [kubernetes/operations/01-01](../../../08_cloud/docs/kubernetes/operations/01-01.설치%20전%20서버%20점검.md) — 설치 전 커널·스왑·방화벽 점검
  - [kubernetes/operations/01-05](../../../08_cloud/docs/kubernetes/operations/01-05.API%20서버%20HA·로드밸런서.md) — API 서버 이름 고정과 앞단 로드밸런서
  - [kubernetes/networking/02-01](../../../08_cloud/docs/kubernetes/networking/02-01.포트%20보안·CNI%20오버레이%20선택.md) — Calico VXLAN 오버레이와 포트 보안 선택
  - [kubernetes/architecture/02-01](../../../08_cloud/docs/kubernetes/architecture/02-01.컨테이너%20런타임%20인터페이스·crictl.md) — `containerd`·CRI 경계와 `crictl` 점검
  - [network/02-01](../../../02_os/docs/network/02-01.bind9·Split%20DNS.md) — `bind9` 권한 영역과 Split DNS
  - [kubernetes-in-action/11-02](../../../08_cloud/book/kubernetes-in-action/11-02.외부%20노출%20—%20NodePort·LoadBalancer·트래픽%20정책.md) — NodePort 와 외부 트래픽 경로
  - [networking-and-kubernetes/04-02](../../../08_cloud/book/networking-and-kubernetes/04-02.CNI와%20kube-proxy.md) — CNI 와 `kube-proxy` 패킷 경로
  - [production-kubernetes/02-01](../../../08_cloud/book/production-kubernetes/02-01.Deployment%20Models%20—%20배포%20모델과%20고가용성%20인프라%20구축.md) — 컨트롤 플레인 HA 와 인프라 배치
- **2단계 · 앱 배포·무중단 교체·RWO·`StatefulSet` (G2)**
  - [kubernetes-in-action/06-03](../../../08_cloud/book/kubernetes-in-action/06-03.lifecycle%20hook과%20Pod%20생애주기%20전체.md) — `preStop` 과 Pod 종료 생애주기
  - [kubernetes-in-action/11-03](../../../08_cloud/book/kubernetes-in-action/11-03.엔드포인트·DNS·토폴로지·readiness.md) — `readinessProbe` 와 엔드포인트 반영
  - [kubernetes-in-action/15-02](../../../08_cloud/book/kubernetes-in-action/15-02.Deployment%20업데이트%20—%20Recreate·RollingUpdate·maxSurge.md) — `RollingUpdate` 와 `maxSurge` 제어
  - [kubernetes-in-action/16-01](../../../08_cloud/book/kubernetes-in-action/16-01.StatefulSet%20기초%20—%20Pets%20vs%20Cattle·ordinal·headless%20Service.md) — `StatefulSet` 고정 식별자와 PVC 바인딩
  - [kubernetes/workloads/02-02](../../../08_cloud/docs/kubernetes/workloads/02-02.Pod%20종료%20코드·Graceful%20Shutdown·비정상%20종료%20진단.md) — PID 1 시그널 전달과 Graceful Shutdown
  - [kubernetes/storage/01-02](../../../08_cloud/docs/kubernetes/storage/01-02.PVC%20장애%20진단.md) — RWO Multi-Attach 교착과 볼륨 상태 진단
  - [kubernetes/operations/03-03](../../../08_cloud/docs/kubernetes/operations/03-03.kubectl%20debug·ephemeral%20container·볼륨%20attach%20장애%20진단.md) — 볼륨 attach 장애 추적과 현장 디버깅
  - [troubleshooting/배포마다 502](../../../troubleshooting/08_cloud/2026-09-12_배포할%20때마다%20잠깐%20나오는%20502.md) — 롤링 배포 중 502 재현과 해소
- **3단계 · Istio 카나리·확장 인증·Gateway API·프로토콜·업그레이드 (G3)**
  - [istio-in-action/04-01](../../../08_cloud/book/istio-in-action/04-01.인그레스%20게이트웨이와%20라우팅.md) — `Gateway` 와 `VirtualService` 역할 분리
  - [istio-in-action/05-01](../../../08_cloud/book/istio-in-action/05-01.위험에%20노출되는%20트래픽을%20줄여%20가는%20순서.md) — `DestinationRule` subset·헤더→가중치 카나리
  - [istio/01-01](../../../08_cloud/docs/istio/01-01.사이드카%20트래픽%20가로채기·iptables%20체인.md) — 사이드카 가로채기와 CNI·`iptables` 경로
  - [istio/03-01](../../../08_cloud/docs/istio/03-01.VirtualService%20라우팅.md) — `VirtualService` `delegate`·매치 순서·라우팅
  - [istio/03-02](../../../08_cloud/docs/istio/03-02.Gateway·TLS%20종료·ext-authz.md) — `extensionProviders`·`AuthorizationPolicy(CUSTOM)` 외부 인증
  - [kubernetes/networking/03-01](../../../08_cloud/docs/kubernetes/networking/03-01.Ingress·Istio·Gateway%20API%20전환.md) — Ingress·Istio·Gateway API 전환 기준
  - [kubernetes-in-action/13-02](../../../08_cloud/book/kubernetes-in-action/13-02.HTTPRoute%20—%20라우팅과%20필터.md) — Gateway API `HTTPRoute` 가중치·필터
  - [proxy/02-04](../../../02_os/docs/proxy/02-04.Envoy%20426·헬스체크%20설계.md) — 사이드카 주입 뒤 HTTP/1.0 `426` 원인과 대응
  - [proxy/03-01](../../../02_os/docs/proxy/03-01.WebSocket%20프록시와%20Upgrade·Connection%20전달.md) — WebSocket `Upgrade`·ALPN 프록시 전달
  - [kubernetes/security/02-01](../../../08_cloud/docs/kubernetes/security/02-01.PodSecurity·securityContext·PSA.md) — PSA `baseline`·PodSecurity 경계와 `AdmissionConfiguration` 예외
- **4단계 · Jenkins(Kaniko)·Argo CD GitOps·재부팅·`etcd` 복구 (G4)**
  - [artifact/container/01-03](../../../07_devops/docs/artifact/container/01-03.이미지%20빌더%20종류·선택.md) — 데몬 없는 Kaniko·BuildKit 빌더 선택
  - [jenkins/03-04](../../../07_devops/docs/jenkins/03-04.GitLab%20연동·이미지%20등록%20파이프라인%20설계.md) — `git push`→이미지 빌드·태그 갱신 파이프라인
  - [jenkins/06-02](../../../07_devops/docs/jenkins/06-02.빌드%20격리·공격%20표면.md) — CI 빌드 격리와 클러스터 배포 권한 분리
  - [helm/01-04](../../../07_devops/docs/helm/01-04.Helm%20values%20스키마·Diff%20검증.md) — `values.schema.json` 과 PR `helm diff` 게이트
  - [helm/03-04](../../../07_devops/docs/helm/03-04.Helmfile.md) — 다중 릴리스 `Helmfile`·`needs` DAG·훅 제어
  - [argocd-up-and-running/01-01](../../../07_devops/book/argocd-up-and-running/01-01.Argo%20CD%20가%20푸는%20문제%20—%20GitOps%20원칙과%20Argo%20생태계.md) — Pull 기반 GitOps 와 CI/CD 경계
  - [argocd-up-and-running/10-01](../../../07_devops/book/argocd-up-and-running/10-01.Application%20여럿을%20순서대로%20—%20헬스%20체크·App-of-Apps%20sync%20wave·Progressive%20Sync.md) — App-of-Apps 와 Sync Wave 순서 제어
  - [argocd-up-and-running/12-01](../../../07_devops/book/argocd-up-and-running/12-01.CI%20와%20Argo%20CD%20잇기%20—%20조정%20주기·Webhook·Tekton.md) — CI·배포 저장소·Argo CD 연동
  - [gitops/01-04](../../../07_devops/docs/gitops/01-04.배포%20롤백%20정책·메커니즘.md) — GitOps 복구 수단 선택·`git revert`·Git 재일치 절차
  - [gitops/04-01](../../../07_devops/docs/gitops/04-01.Argo%20CD%20초기%20구축·Kustomize%20전환%20트러블슈팅.md) — `server.insecure` 쿠키 루프·`spec.source.directory` 고착·Kustomize v5 `commonLabels` 충돌 복구
  - [argocd-up-and-running/14-01](../../../07_devops/book/argocd-up-and-running/14-01.GitOps%20다음%20걸음%20—%20저장소%20구조·Rendered%20Manifests·승격.md) — 저장소 구조·Image Updater write-back·`alphabetical` 등 갱신 전략
  - [kubernetes/operations/01-03](../../../08_cloud/docs/kubernetes/operations/01-03.노드%20NotReady·장애%20복구.md) — `master`/`worker` 재부팅·NotReady 복구
  - [kubernetes/operations/02-02](../../../08_cloud/docs/kubernetes/operations/02-02.클러스터%20업그레이드·ETCD%20백업·복구.md) — `etcd` 스냅샷 백업과 복구 절차

### 선택 문서 (막힐 때·심화 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| 1단계 보조 | [kubernetes/operations/01-04](../../../08_cloud/docs/kubernetes/operations/01-04.클러스터%20사양%20산정.md) · [production-kubernetes/03-01](../../../08_cloud/book/production-kubernetes/03-01.OCI·CRI%20명세와%20런타임%20선택.md) · [networking-and-kubernetes/05-02](../../../08_cloud/book/networking-and-kubernetes/05-02.Service%205유형%20—%20ClusterIP에서%20LoadBalancer까지.md) · [kubernetes/networking/01-02](../../../08_cloud/docs/kubernetes/networking/01-02.Service·Ingress%20접속%20불가%20진단.md) · [proxy/02-02](../../../02_os/docs/proxy/02-02.ingress-reverse-proxy.md) · [cks-study-guide/02-02](../../../08_cloud/book/cks-study-guide/02-02.노드와%20접근%20지점%20지키기%20—%20메타데이터·바이너리%20검증.md) | 클러스터 사양 산정, CRI 명세, Service 5유형, 접속 불가 진단, 리버스 프록시 계층, 클라우드 메타데이터·바이너리 검증을 보강할 때 |
| 2단계 보조 | [kubernetes-in-action/06-02](../../../08_cloud/book/kubernetes-in-action/06-02.liveness·startup%20probe로%20컨테이너%20건강%20유지.md) · [15-03](../../../08_cloud/book/kubernetes-in-action/15-03.rollout%20제어와%20배포%20전략%20—%20pause·faulty·rollback·전략%205종.md) · [16-02](../../../08_cloud/book/kubernetes-in-action/16-02.StatefulSet%20동작%20—%20미싱%20파드·노드%20장애·스케일·retention.md) · [16-03](../../../08_cloud/book/kubernetes-in-action/16-03.StatefulSet%20업데이트와%20Operator%20—%20partition·OnDelete·CRD.md) · [workloads/01-01](../../../08_cloud/docs/kubernetes/workloads/01-01.파드%20템플릿%20변경·재기동.md) · [storage/01-01](../../../08_cloud/docs/kubernetes/storage/01-01.NFS%20CSI·PVC%20수명·불변성.md) · [actuator/01-01](../../../09_spring/docs/actuator/01-01.Spring%20Boot%20Actuator%20엔드포인트와%20프로덕션%20보안.md) · [kubernetes-patterns/13-01](../../../08_cloud/book/kubernetes-patterns/13-01.Service%20Discovery%20—%20고정%20엔드포인트로%20동적%20Pod를%20찾기.md) · [kubernetes-patterns/20-01](../../../08_cloud/book/kubernetes-patterns/20-01.Configuration%20Resource%20—%20ConfigMap과%20Secret으로%20설정%20분리.md) · [롤아웃 중 일부 Pod 쓰기](../../../troubleshooting/08_cloud/2026-09-22_롤아웃%20중%20일부%20Pod%20에만%20몰린%20쓰기.md) | Probe 구분, 헬스 엔드포인트 보안·경로, 롤아웃 제어, `StatefulSet` 장애·업데이트, 파드 재기동, PVC 수명, `Service` 디스커버리·외부 노출 경계, `ConfigMap`·`Secret` 주입과 갱신 경계를 대조할 때 |
| 3단계 보조 | [istio-in-action/02-01](../../../08_cloud/book/istio-in-action/02-01.배포와%20릴리스를%20가르는%20첫%20실습.md) · [10-01](../../../08_cloud/book/istio-in-action/10-01.프록시는%20다%20알고%20있고%20사람은%20못%20읽는다.md) · [14-01](../../../08_cloud/book/istio-in-action/14-01.Envoy를%20새로%20빌드하지%20않으려고%20낸%20네%20개의%20문.md) · [istio-in-action/00-02](../../../08_cloud/book/istio-in-action/00-02.부록%20—%20사이드카%20부품과%20VM%20파일.md) · [istio-in-action/03-01](../../../08_cloud/book/istio-in-action/03-01.Envoy가%20맡는%20일과%20Istio가%20보태는%20일.md) · [istio-in-action/06-01](../../../08_cloud/book/istio-in-action/06-01.실패를%20견디는%20일을%20프록시로%20옮겼을%20때.md) · [istio/01-02](../../../08_cloud/docs/istio/01-02.사이드카%20시동·종료%20순서.md) · [02-01](../../../08_cloud/docs/istio/02-01.xDS%20동기화%20프로토콜.md) · [kubernetes-in-action/13-01](../../../08_cloud/book/kubernetes-in-action/13-01.Gateway%20API%20개념과%20Gateway%20배포.md) · [proxy/01-10](../../../02_os/docs/proxy/01-10.인증%20위임·OAuth2%20Proxy·API%20Gateway.md) | Envoy 디버깅·확장 경로, 사이드카 시동·종료 순서, xDS 동기화, Gateway 배포, 앞단 인증 위임, 사이드카 주입·CNI·Envoy 데이터 플레인, 타임아웃·재시도·커넥션 풀·서킷 브레이커를 확인할 때 |
| 4단계 CI/CD·GitOps | [artifact/container/01-01](../../../07_devops/docs/artifact/container/01-01.컨테이너%20안%20빌드가%20문제가%20되는%20이유.md) · [01-04](../../../07_devops/docs/artifact/container/01-04.데몬%20없는%20이미지%20빌드의%20등장%20배경.md) · [jenkins/06-01](../../../07_devops/docs/jenkins/06-01.인증·인가와%20시크릿.md) · [07-01](../../../07_devops/docs/jenkins/07-01.K8s%20위%20Jenkins·동적%20Pod.md) · [helm/03-01](../../../07_devops/docs/helm/03-01.Helm%20Hook.md) · [helm/04-02](../../../07_devops/docs/helm/04-02.Helm%20보안·시크릿·차트%20서명.md) · [kubernetes-in-action/05-03](../../../08_cloud/book/kubernetes-in-action/05-03.멀티%20컨테이너·init·네이티브%20사이드카와%20삭제.md) · [argocd/04-01](../../../07_devops/book/argocd-up-and-running/04-01.Application%20관리하기%20—%20소스·대상·Helm·Kustomize%20와%20삭제·finalizer.md) · [05-01](../../../07_devops/book/argocd-up-and-running/05-01.Application%20동기화%20—%20자동%20동기화·Sync%20Option·Hook·Sync%20Wave%20와%20차이%20무시.md) · [gitops/01-01](../../../07_devops/docs/gitops/01-01.배포%20전략%20비교%20—%20Rolling·Recreate·Blue-Green·Canary·A-B·Shadow.md) · [01-05](../../../07_devops/docs/gitops/01-05.배포%20순서·Sync%20Wave·Health%20경계.md) · [cicd-patterns/05-01](../../../07_devops/book/cicd_cicd-patterns/05-01.Exploring%20Structural%20CICD%20Design%20Patterns.md) · [06-01](../../../07_devops/book/cicd_cicd-patterns/06-01.Deployment%20Strategies%20for%20Structural%20Patterns.md) · [13-01](../../../07_devops/book/cicd_cicd-patterns/13-01.Exploring%20Anti-Patterns%20for%20CICD%20Design%20Pattern%20Deployments.md) · [kubernetes-patterns/25-01](../../../08_cloud/book/kubernetes-patterns/25-01.Secure%20Configuration%20—%20민감한%20설정을%20안전하게%20다루기.md) · [kubernetes-patterns/26-01](../../../08_cloud/book/kubernetes-patterns/26-01.Access%20Control%20—%20RBAC으로%20누가%20무엇을%20할%20수%20있는지.md) · [kubernetes-patterns/30-01](../../../08_cloud/book/kubernetes-patterns/30-01.Image%20Builder%20—%20클러스터%20안에서%20이미지를%20빌드하기.md) | 데몬 없는 빌드 배경, 클러스터 내부 `rootless` 이미지 빌드와 GitOps CD 계층 경계, Jenkins 동적 Pod·시크릿, Helm 훅·`createSecret: false` 선주입, Native Sidecar 종료 순서, Sync Option, GitOps Out-of-Cluster 시크릿 암호화(`SealedSecrets`·`ESO`·`SOPS`) 비교, API 세 관문·`ServiceAccount`·RBAC 최소 권한, CI/CD 패턴·안티패턴을 보강할 때 |
| 4단계 장애·복구 | [kubernetes/operations/02-01](../../../08_cloud/docs/kubernetes/operations/02-01.etcd%20헬스·유지보수.md) · [production-kubernetes/02-02](../../../08_cloud/book/production-kubernetes/02-02.Deployment%20Models%20—%20머신%20자동화와%20업그레이드.md) · [다 죽은 클러스터](../../../troubleshooting/08_cloud/2026-09-09_아무도%20안%20죽었는데%20다%20죽은%20클러스터.md) · [업그레이드 2분 뒤 멈춘 클러스터](../../../troubleshooting/08_cloud/2026-09-14_업그레이드%202분%20뒤%20멈춘%20클러스터.md) | `etcd` 헬스·유지보수, 업그레이드·장애 사례를 대조할 때 |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - Kubernetes Docs(`kubeadm`·`PodSecurity`·`StatefulSet`·Gateway API) · `etcd` Docs
  - Calico VXLAN Docs · `containerd` · HAProxy 2.8 · `bind9`
  - Istio Docs(Traffic Management·`MeshConfig`·CNI·Protocol Selection)
  - Jenkins · Kaniko · Helm(`values.schema.json`) · Helmfile
  - Argo CD · Argo CD Image Updater
- **실습 환경·저장소**
  - GCP `k8s-cluster` 4VM(`worker_count=2`, G1 3VM 구축 뒤 G2 확장, `pd-standard`, 온라인 `enable_airgap=false`) 위에서 1모듈 직렬로 구축한다.
  - 월 ₩50,000 상한 내 고정비를 최소화한다. 완료 직후 삭제하지 않고 단기 2순위 `security-pki-mtls` 로 `enable_airgap=true` 전환해 이어 쓴다.
  - 실전 코드는 2-Repo 로 나눠 관리한다(`runners-lab` 은 보조 참조). 앱 소스·CI 는 [`k8s-practice-app`](https://github.com/scofe97/k8s-practice-app) 에 둔다. 플랫폼·GitOps·인프라·내부 Helm 은 [`k8s-practice-manifest`](https://github.com/scofe97/k8s-practice-manifest)(`infra/`, `bootstrap/`, `charts/`, `apps/`, `platform/`, `scripts/`)에 둔다.
  - 앱·`Dockerfile`·`Jenkinsfile`·매니페스트는 이전 실습 초안을 위 2-Repo 폴더 구조로 옮겨 출발점으로 쓴다. 기존 `Jenkinsfile` 은 실행 검증 전 초안으로 다루고, 평문 비밀번호는 `Secret` 선주입으로 바꾼다.
  - 내부 Helm 1단계: `k8s-practice-manifest/charts/` 인라인 차트 + `values.schema.json` 으로 시작한다. Harbor OCI 발행 전환은 단기 2 `security-pki-mtls` 에서 수행한다.
- **제외 범위**
  - 폐쇄망 PKI·mTLS(`security-pki-mtls` 트랙 소유)
  - LGTM·OTel/Tempo·SLI/SLO(`observability-slo` 트랙 소유)
  - Cilium eBPF/Hubble·Argo Rollouts/k6·FinOps(`k8s-ops-advanced` 트랙 소유) · `_digest/` 전량



## 공부 방식

읽고 끝내지 않는다. 면접 추가 질문 공세와 장애 현장에서 실측 근거가 즉시 나오도록 아래 여섯 단계를 매 단계 반복한다.

- 예측 먼저
- 구축·관측
- 깨뜨리기 실험
- 증상 역색인
- 사흘 뒤 블라인드 드릴
- 단계별 3분 면접 구두 방어 및 이력서 시나리오 발전 포인트 메모



## 진행 상태 정본

- [STATE.md](STATE.md)



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/k8s-cluster-gitops/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·구현·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
