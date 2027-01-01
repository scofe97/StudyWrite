# G2 학습 이력

> [STATE.md](STATE.md) 8KB 상한과 [STATE-history.md](STATE-history.md) 15,000자 상한 유지를 위해 G2 상세 이력을 별도 보존한다.



## 12-28 G2 축 1 무중단

G2 필수 정본 5편과 보조 1편을 예측·토론·정본 대조로 마쳤다. 세션 끝 1문항은 사용자 정본 열람 요청으로 생략했다.

- **문항 1 (`11-03`·`06-02`·`15-02` §5)**: 원인은 `일치`(독립)다. 해결(`startupProbe` 분리)은 `몰랐던 사실`(`도움받음`→재질문 1/3 통과)이다.
  - 비교(`readinessProbe` 공유 DB·외부 API 포함 추정)는 `잘못 알던 인과`였다. 토론 1회로 10대 동시 탈락·전면 장애를 자력 교정했다.
- **문항 2 (`06-03`·`02-02`)**: 병렬 경합과 `preStop: sleep`·예산은 `몰랐던 사실`(`도움받음`)이다.
  - 재질문 2/3(`15초 + 18초 > 30초`)은 독립 통과했다.
- **문항 3 (`06-03`·`02-02`)**: PID 1 셸 함정·`exec form` 은 `일치`(독립)다. `Exit Code: 137` 3갈래는 `도움받음` 뒤 재질문 3/3 을 통과했다.
- **문항 4 (`15-02` §1~§4)**: `maxSurge`/`maxUnavailable`·`0/0` 불가·`replicas: 1` `25%` 계산·`Recreate` 모두 `일치`(독립)다.
- **대조·보강 후보**: 판정 표 이견 없었다. `06-02` `readiness` DB 서술과 `11-03` 경계 충돌을 보강 브리프로 관제 메인에 보고했다.



## 12-28 G2 축 2 스토리지

G2 필수 정본 3편과 보조 1편의 예측·토론·정본 대조를 마쳤다.

- **문항 1 (`01-02`·`15-02`)**: 블록 CSI 대 NFS CSI 원인과 `Recreate`·`maxSurge: 0` 은 `일치`다.
  - 구 파드 삭제 일시 해소 추정은 `잘못 알던 인과`였다. 토론 뒤 구 RS 재생성을 자력 교정했다.
  - 비교는 `nodeSelector` SPOF 가 `일치`였다. `StatefulSet` 독립 RWO PVC 는 `도움받음` 뒤 재질문 1/3 을 통과했다.
- **문항 2 (`03-03`·`01-02`)**: 1시간 TTL 만료와 Attach 차단(`FailedMount` 미생성)은 `일치`다.
  - 해결은 워커 `dmesg` 오추정(`잘못 알던 인과`)이었다. 재질문 2/3 도 `VolumeAttachment` 누락으로 `도움받음` 을 유지했다.
  - 비교(`--force` 정상 앱 종료 오해)는 `잘못 알던 인과`였다. 토론 뒤 단절 노드 생존·이중 쓰기 스플릿 브레인을 자력 교정했다.
- **문항 3 (`16-01`)**: 부팅 순환 2고리(`Parallel`·`publishNotReadyAddresses`)는 `도움받음` 뒤 재질문 3/3 을 통과했다.
- **문항 4 (`01-01`)**: `Bound` PVC `accessModes` 불변 `SyncError`·`RWX` 보호는 `도움받음` 으로 다음 검증에 넘겼다.
- **대조·브리프**: 판정 표 이견 없었다. `storage/` 우선순위 상 후보인 `Kubernetes CSI 공식 아키텍처` 신규 정본 브리프를 메인에 전달했다.
- **설명 효과**: `preStop` 타임라인·`describe`/`dmesg` 스니펫·`StatefulSet` 사물함/순환 도식은 `도움됨`이다. PVC 불변 도식은 `모름`이다.



## 12-29 G2 실측 1차

GCP 4VM 환경에서 Step 1~3 을 실측하고 4VM 을 정지했다. Step 4~5 와 3분 방어는 2차 세션으로 이월한다(`level`·`last_verified`·`blocked_count` 미변경).

- **Step 1 (3노드 확장)**: `known_hosts` 정리와 `lab-master` `~/.kube/config`(`O=kubeadm:cluster-admins`) 복사를 마쳤다. `lab-worker-2` 는 `g1-node-setup.sh` 와 `kubeadm join` 으로 `Ready`(`v1.35.12`)가 됐다.
- **Step 2 (스토리지 기반)**: `lab-bastion` NFS 서버(`/srv/nfs/k8s`), 3노드 `nfs-common`, `helm` 3 을 구성했다. `g2-csi-install.sh --step all` 로 `pd.csi` (`attachRequired=true`)·`nfs.csi` (`false`)와 SC 2종을 검증했다.
- **Step 3-1 (앱 배포)**: `k8s-practice-app:0.1.0`(`linux/amd64`)을 워커 2대 `ctr -n k8s.io` 에 반입했다. `apps/demo-app/` 5종과 선주입 `Secret` 을 배포하고 `:30080` 충돌 정리와 HAProxy backend 에 `worker-2` 를 추가한 뒤 12회 분산과 `secretInjected:true` 를 확인했다. `worker-2` 추가는 스크립트 적용 완료 표지 기준이다. `haproxy -c`·`grep` 확인 출력은 미보존이며, 다음 VM 기동 시 `/etc/haproxy/haproxy.cfg` 를 재확인할 예정이다.
- **Step 3-2 (가짜 `Ready`·`startupProbe`)**:
  - `FAKE_READY_MODE=true` 에서 `readinessProbe` 제거 시 `1/1`·`READY=true,true,true` 로 `2 503` 이 유출됐다. `/app/actuator/health/readiness` 복구 시 `0/1`·`READY=true,true,false` 로 `12 200` 차단됐다.
  - `STARTUP_DELAY_MS=25000`(기동 ~44초) 무-`startupProbe` + 임시 `liveness`(5초/5초/3회) 에서 Liveness 재시작(`RESTARTS=1`, `preStop` 선행)을 재현했다. `startupProbe`(3초×25회) 추가 뒤 `RESTARTS=0` 으로 `rollout` 완료(조회 시점 `AGE 47s`)했다.
- **Step 3-3 (롤링 `502`·PID 1 `137`)**:
  - `graceful` + `preStop: sleep 10` 8워커 부하 롤링은 `7,501 / 7,501` `200 OK`(`502` 0건)를 통과했다. `SERVER_SHUTDOWN=immediate` + 무-`preStop`(`/app/work?delayMs=300`)에서 `502` 23건을 재현했다. 이 구간에는 `delete deploy` 후 재적용이 포함돼 `preStop`/`graceful` 단독 효과 분리 실험이 아니었다.
  - `exec` 폼(`PID 1=java`, `grace 10s`, 삭제 `1.361s`)과 단일 꼬리 `sh -c`(`grace 10s`, 삭제 `1.016s`)는 종료 코드가 미측정이다. 꼬리 명령 `sh -c "echo ...; java ..."`는 `grace 8s`, 삭제 `2.028s`, `liveness` 재시작 `Last State` `143`이었다. 비꼬리 `sh -c "java ...; echo done"`은 `grace 8s`, `PID 1=sh`, 삭제 `9.056s`, 재시작 `137`이었다. BusyBox `ash` 의 꼬리 명령 자동 `exec` 최적화도 확인했다.
- **산출물·브리프**: `apps/demo-app/` 5종과 `labs/g2-workloads-storage-baseline.md` 를 저장했다(미커밋). `02_os/docs/filesystem/` 보강 브리프(문서 작성 트랙 위임)와 보강 후보 3건·운영 교훈을 관제 메인에 보고했다.



## 12-30 G2 실측 2차

앞 편 지연 검증(2문항 중 1막힘, `기본` 유지) 뒤 GCP 4VM 을 기동해 Step 4~5 를 모두 실측하고 4VM 을 정지했다. G2 Phase 4(3분 구두 방어·시나리오 메모·커밋 승인)는 다음 세션으로 넘긴다.

- **지연 검증 (2문항 중 1막힘, ZPD `기본` 유지)**:
  - 문항 1(`11-03` 공유 DB·외부 결제 게이트웨이 `readinessProbe` 포함 시 10대 동시 탈락): 독립 통과(`?` 없음, 해소).
  - 문항 2(`03-03`·`01-02` `Events: <none>` RWO 교착·`delete pod` 함정): `maxSurge: 0` 만 독립 통과했다. `VolumeAttachment`·구 RS `desired: 1` 유지·`scale rs 0` 은 되묻기 2회 뒤 공개하고 Step 4 실측으로 보강했다.
- **Step 4 (RWO Multi-Attach 교착·복구·예방)**:
  - **4-1 대조**: 동일 `ReadWriteOnce` 선언에서 `rwo-nfs-app`(`nfs-rwx`, `attachRequired=false`)은 워커 2대 모두 `1/1 Running` · `VolumeAttachment` 0건으로 교착이 가려졌다. `rwo-block-app`(`gce-pd-rwo`, `attachRequired=true`, `maxSurge: 1`)은 롤링 재시작 시 구 파드(`worker-1` `1/1`)와 신 파드(`worker-2` `0/1 ContainerCreating`)가 교착됐다. `VolumeAttachment`(`ATTACHED=true`, `worker-1`)와 `FailedAttachVolume` 을 함께 확인했다.
  - **4-2 복구·예방**: 구 파드 `delete pod` 시 구 RS 가 삭제 직후 즉시 재생성(8초 대기 뒤 조회에서 `AGE 8s`)해 `worker-1` 교착을 유지하는 함정을 확인했다. `kubectl scale rs <구-RS> --replicas=0` 으로 조회 시점 `VolumeAttachment` `AGE 19s`(상한)에 `worker-2` 로 옮겨 복구했다. 이어서 `maxSurge: 0, maxUnavailable: 1` 패치 롤링(조회 시점 신 파드 `AGE 25s`)을 실측했다. `CronJob`(`Forbid`·`activeDeadlineSeconds: 60`)은 `suspend: true` 적용·설정값만 확인했다(Job 미실행; 동일 CronJob 의 Job 간 중첩만 차단하며 별도 Deployment 충돌은 미방지).
- **Step 5 (`StatefulSet` 부팅 고착·공유 `RWX`·PVC 불변)**:
  - **5-1 (`StatefulSet`)**: `OrderedReady`(`peer-app-0` 고착·`peer-app-1` 미생성)와 `Parallel` 단독(양쪽 `0/1`, `DNS_NOT_PUBLISHED`)을 실측했다. `publishNotReadyAddresses: true` 패치 후 조회 시점 `AGE` 차 4s 이내(`17s`→`21s`)에 양쪽 `1/1` 과 양방향 DNS 해석을 확인했다. 독립 RWO PVC 2개(`data-peer-app-0`·`1`)의 `/data/owner.txt` 분리 유지도 확인했다.
  - **5-2 (`RWX`·불변)**: `shared-rwx-pvc`(`ReadWriteMany`, `Prune=false`)에 `rwx-writer`(1대 `rw`)가 기록했다. 워커 2대 `rwx-reader`(`volumeMounts[].readOnly: true`)는 읽기 성공과 `Read-only file system` 차단을 검증했다. `rwo-nfs-pvc` `accessModes` 변경 시 `kubectl apply --dry-run=server` 로 API 서버의 `spec is immutable` 거부를 확인했다(Argo CD `SyncError` 는 G4 도입 뒤 실측 예정).
- **산출물·상태**: `apps/g2-storage/` 5종(`namespace.yaml` 포함), `apps/g2-stateful/` 3종, `labs/g2-workloads-storage-baseline.md` Step 1~5 완성본을 저장했다(미커밋). 4VM 은 모두 `TERMINATED` 로 정지했다(임시 1Gi GCE PD 3개는 클러스터 상태 보존을 위해 유지).



## 01-01 G2 Phase 4 마감

이틀 뒤(2027-01-01) VM 정지(VM 연산 비용 ₩0, 부트 디스크·유지 중인 1Gi PD 3개 스토리지 비용 별도) 상태에서 막힌 축 지연 검증 4문항, 3분 구두 방어 3주제, 시나리오 발전 메모를 마치고 G2 를 마감했다.

- **지연 검증 (4문항 중 3막힘, ZPD `기본 → 입문`, 고확신 오답 없음)**:
  - 문항 1 (`03-03`·`01-02` `Events: <none>` `VolumeAttachment`·`kubectl rollout history`): 막힘이다. 최초 `PV`/`PVC` 오추정 뒤 블록 대 NFS 파일시스템 곁질문 2회로 보류했다가 재확인했으나 "attach 상태 별도 리소스" 개념만 떠올리고 리소스명·명령에 미도달했다.
  - 문항 2 (`03-03`·`01-02` `delete pod` 함정·`scale rs 0`): 독립 통과다(`?` 없음). 구 RS 재생성 원인과 `kubectl scale rs <구-RS> --replicas=0` 즉시 복구를 자력 도출했다.
  - 문항 3 (`01-01` `Bound` PVC `accessModes` 불변 `SyncError`·전환): 부분 막힘이다. 불변 원인은 통과했으나 전환 절차(되묻기 2회 뒤 `Retain` 선전환 도달)와 용량 확장 PV 교체 오해를 교정했다.
  - 문항 4 (`01-01` 공유 `RWX` 보호 `Prune=false`·Writer/`readOnly: true` Reader): 막힘이다. 최초 `Prune=false` 추가 방향과 마운트 분리 구체화에 미도달해 설명했다(이후 방어 3에서 자력 회복).
- **3분 구두 방어 (3주제 완료)**:
  - **방어 1 (무중단 롤링·가짜 `Ready`·PID 1)**: `readinessProbe`·`SIGTERM`/`EndpointSlice` 병렬 경합·`preStop: sleep 10`·PID 1 `ENTRYPOINT` 를 통과했다. 꼬리질문으로 `startupProbe`·`143`(`128+15`) 대 `137`(`128+9`)을 자답하고 `SERVER_SHUTDOWN=graceful`·시간 예산(`10s+20s<35s`)을 보충했다.
  - **방어 2 (RWO 사각지대·진단·복구·예방)**: NFS CSI `attachRequired=false` 대 블록 CSI `true`·`Recreate`·`CronJob`(`Forbid`·`activeDeadlineSeconds`)을 통과했다. 꼬리질문으로 `scale rs 0` 과 `maxSurge: 0` 을 보강했다.
  - **방어 3 (`StatefulSet`·공유 `RWX`·불변)**: `Parallel`·`publishNotReadyAddresses: true`·`Prune=false`·`Retain` 을 통과했다. 꼬리질문으로 파드별 독립 PV·PVC(`volumeClaimTemplates`, 노드당에서 파드당으로 자체 교정)·`Bound` PVC 불변·Writer 1대/`readOnly: true` Reader 분리를 통과했다.
- **취약 축·설명 효과**: 학습자가 **NFS·CSI 고도화 질문**을 가장 자신 없는 대목으로 지정했다. NFS 서버 커널(`[nfsd]`) 단일 중재 대 블록 디스크 다중 커널 페이지 캐시·메타데이터 파괴 ASCII 도식은 이해 확인으로 기록했다.
- **G2 시나리오 발전 포인트**:
  1. 무중단 롤링·가짜 `Ready`·PID 1: `FAKE_READY_MODE` `503` 유출(2/12)을 `readinessProbe`(`EndpointSlice` `conditions.ready: false`)로 차단했다. 느린 기동(44초) 조기 재시작은 `startupProbe` 로 `RESTARTS=0` 해소했다. 8워커 부하 롤링 `graceful`+`preStop: sleep 10`(`<35s`)은 `7,501/7,501` `200 OK`였고 `immediate`는 `502` 23건이었다. `immediate`는 `delete deploy` 후 재적용 구간을 포함해 `preStop`/`graceful` 단독 효과 분리 실험이 아니었다. `exec` 폼(`1.361s`, 코드 미측정)·`sh -c` 꼬리(`143`, `2.028s`) 대 비꼬리 셸(`137`, `9.056s`)을 대조했다.
  2. RWO Multi-Attach 사각지대·복구·예방: 동일 `RWO` 선언에서 NFS CSI(`attachRequired=false`)와 블록 CSI(`attachRequired=true`)를 대조했다. 교착 시 `VolumeAttachment`와 `kubectl rollout history` 조회를 실측했다. `--event-ttl` 1시간 만료(`Events: <none>`) 상태 재현만 미실측(Phase 4 구두 검증)이다. `delete pod` 즉시 재생성(8초 대기 뒤 조회 `AGE 8s`) 함정을 확인했다. `scale rs 0`(조회 `VolumeAttachment` `AGE 19s`) 복구와 `maxSurge: 0, maxUnavailable: 1`(신 파드 `AGE 25s`)을 실측했다. `CronJob`(`Forbid`·`activeDeadlineSeconds`)은 `suspend: true` 설정값만 확인했다(Job 미실행).
  3. `StatefulSet`·공유 `RWX`·PVC 불변: 피어 DNS 순환 고착을 `Parallel`+`publishNotReadyAddresses: true` 로 해소(조회 `AGE` 차 4s 이내)하고 독립 RWO PVC 분리를 실측했다. 공유 `RWX`(Writer 1대/`readOnly: true` Reader 2대)로 커널 쓰기 차단을 검증했고, `Prune=false` 는 Argo CD 미설치 상태라 G4 에서 검증 예정이다. `Bound` PVC `accessModes` 변경 시 `kubectl apply --dry-run=server` 로 API 서버의 `spec is immutable` 거부를 확인했다(Argo CD `SyncError` 는 G4 도입 뒤 실측 예정).
- **보강 후보 (관제 메인 위임)**:
  1. 블록 디스크(`ext4`·`xfs`) 다중 노드 RW+RW·RW+RO 페이지 캐시·메타데이터 파괴 대 NFS 서버 커널(`[nfsd]`) 단일 중재 좌우 대조 절 보강.
  2. VFS·페이지 캐시·dentry/inode 캐시 `docs/` 정본 정리 및 `LML 05-01`·`SP 08-02`·`kernel 02-03` 중복·링크 경계 점검.
