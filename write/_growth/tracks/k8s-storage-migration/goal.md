# K8s CSI 교체·스냅샷 DR

> [상위 방향](../../goal.md)(변하지 않는 근본)을 K8s CSI 무손실 교체·VolumeSnapshot 정합성·Velero 백업 부하 제어에 적용하는 실무 트랙이다.

## 일정

- **예상 기간**: 14d (2주)
- **실제 진행**: 착수 대기 (-)
- **보관 위치**: 완료 후 `write/_growth/tracks/completed/k8s-storage-migration/` 으로 이동



## 최종 목표

- PVC·PV 불변 필드와 `CSIDriver`(`attachRequired`·`fsGroupPolicy`) 동작을 설명한다. `VolumeSnapshot` 3종과 Velero 볼륨 이동 3방식도 설명한다.
- GCP `k8s-cluster` 3VM 에서 CSI 무손실 교체·롤백, 정합성 스냅샷 복원, Velero 부하 제어 구성을 직접 구축한다.
- NFSv4 `root_squash` 권한 충돌과 `FailedMount` 없는 `VolumeAttachment` Detach 정체를 진단한다. 백업 시간대 `%iowait` 급등 원인도 분리한다.
- 데이터 유실 `0B`, 체크섬 일치, 다운타임·롤백 시간, `%iowait`·p99 지연 개선 실측 근거로 3분 안에 구두 방어한다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1** | 1주차 전반 (+5d) | - | **불변 PV 제약 CSI 무손실 교체**: 기존 `csi-driver-nfs` 에서 신규 `StorageClass`·CSI 로 Stateful 워크로드 데이터를 이전한다. `PVC.spec.storageClassName`·`PV.spec.csi.driver` 불변 제약과 삭제 시 PV 전소 위험, NFSv4 `root_squash`·`fsGroup` 권한 충돌을 시드로 둔다. `helm uninstall`·삭제 전 구 PV 를 `reclaimPolicy: Retain` 으로 패치하고 `StatefulSet` 의 `whenScaled`·`whenDeleted` 도 `Retain` 으로 확인한다. 쓰기 정지(`replicas=0`) 뒤 병행 PVC `rsync -aHAX --numeric-ids --delete` 를 실행한다. 읽기 전용 검증 파드에서 `rsync -aHAXinc --delete`·`sha256sum -c`·UID·GID 를 전수 대조한다. `findmnt`·`stat`·`id` 로 NFSv4 `root_squash`·`fsGroup` 충돌을 진단해 정적 소유 일치나 `all_squash`+`anonuid`·`anongid` 로 해소한다. 신규 PVC 컷오버 뒤 기동 이상을 가정한 즉시 롤백(역방향 `rsync` 금지)과 구 PV·파드 `0건` 확인 뒤 구 CSI 5단계 안전 제거를 리허설한다. 데이터 유실 `0B`, 다운타임, 롤백 소요 시간을 실측하고 3분 구두 방어·커리어 발전 메모를 마친다. |
| **G2** | 2주차 전반 (+10d) | - | **VolumeSnapshot 정합성과 Detach 복구**: `external-snapshotter` 3종 오브젝트(`VolumeSnapshot`·`VolumeSnapshotContent`·`VolumeSnapshotClass`), `deletionPolicy`(`Delete` 대 `Retain` 패치·정적 재바인딩), Finalizer 삭제 보호를 실측한다. `dataSourceRef` 복원·복제 5대 제약(`apiGroup` 누락 거부, `readyToUse`, `restoreSize` 하한, 동일 CSI, `volumeMode`·`WaitForFirstConsumer`)을 검증한다. 쓰기 중인 DB 에서 훅 없는 크래시 일관성 스냅샷과 `fsfreeze`·DB 잠금(`FLUSH TABLES WITH READ LOCK`·`UNLOCK TABLES` 보장) 앱 정합성 스냅샷의 복원 결과를 대조한다. 노드 강제 단절을 주입해 `FailedMount` 없이 `VolumeAttachment` Detach 가 정체되는 장애를 재현한다. `CSIDriver`(`attachRequired: true` 대 `false`)·`CSINode`·`VolumeAttachment` 구조에 따라 6분 타임아웃과 전원 차단 확인 뒤 `out-of-service` taint 강제 Detach 절차를 안전 복구한다. `attachRequired: false` RWO 사각지대 대응(`ReadWriteOncePod`·`Recreate`)을 점검한다. 복원 정합률과 Detach 복구 RTO 를 실측하고 3분 구두 방어·커리어 발전 메모를 마친다. |
| **G3** | 2주차 후반 (+14d) | - | **Velero iowait 억제와 DR 검증**: Velero 볼륨 데이터 이동(FSB `pod-volume backup`·CSI `snapshotMoveData` `data-mover backup`) 실행 중 워커 노드 CPU `%iowait` 급등과 인접 앱 p99 지연 스파이크를 재현한다. `velero backup describe --details`·`datauploads`·`podvolumebackups`·`backuprepositories` 시각 대조 뒤 `iostat -x 1`(`r_await`·`aqu-sz`)·`pidstat -d -l 1`·`/proc/<PID>/cmdline` 으로 백업·유지보수·타 원인을 분리한다. `node-agent` ConfigMap 의 `loadConcurrency`(`globalConfig`·`perNodeConfig`·`prepareQueueLength`), `loadAffinity` 노드 분산, `podResources`(4필드 완비), `--parallel-files-upload`·`--parallel-blocks-upload` 하향, `CRON_TZ` 시각 분산을 적용한다. 튜닝 전후 노드 `%iowait`·`r_await` 와 인접 서비스 p99 지연을 실측 비교한다. `--namespace-mappings` 격리 복원으로 `Completed` 백업의 숨은 빈틈(`root_squash` 소유권 유실·`StorageClass` 치환·DB 기동)을 검증한다. 3분 구두 방어와 커리어 발전 메모를 마친 뒤 GCP 3VM 모듈을 `terraform destroy` 해 고정비 `$0` 에 복귀한다. |



## 학습 문서·자료

트랙의 모든 문서를 다 읽지 않는다. 단계별 필수 정본을 먼저 소화하고 선택 문서는 막히거나 심화가 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본)

- **1단계 · 불변 PV 제약 CSI 무손실 교체와 NFS 권한 해소 (G1)**
  - [storage/01-03](../../../08_cloud/docs/kubernetes/storage/01-03.CSI%20드라이버%20교체와%20기존%20PV%20데이터%20이전.md) — API 불변 필드, 이전 3전략, `Retain`·`rsync`·`SHA-256` 검증, 롤백과 구 CSI 5단계 제거
  - [storage/01-01](../../../08_cloud/docs/kubernetes/storage/01-01.NFS%20CSI·PVC%20수명·불변성.md) — `Delete`·`onDelete` 분기, `StatefulSet` PVC 보호, `root_squash`·`fsGroup` 충돌
- **2단계 · VolumeSnapshot 정합성과 VolumeAttachment Detach 복구 (G2)**
  - [storage/01-04](../../../08_cloud/docs/kubernetes/storage/01-04.VolumeSnapshot·스냅샷%20복원·PVC%20복제.md) — `external-snapshotter` 3종, `dataSourceRef` 5제약, 크래시 대 앱 정합성
  - [storage/02-01](../../../08_cloud/docs/kubernetes/storage/02-01.CSI%20아키텍처·CSIDriver·VolumeAttachment.md) — CSI 사이드카 5종, `CSIDriver`, Detach 역순과 `ReadWriteOncePod`
- **3단계 · Velero 볼륨 데이터 이동 부하 제어와 격리 복원 검증 (G3)**
  - [operations/02-03](../../../08_cloud/docs/kubernetes/operations/02-03.Velero%20백업과%20볼륨%20데이터%20이동.md) — 볼륨 백업 3방식, `node-agent` 부하 제어, `%iowait` 진단, 격리 복원 리허설
  - `k8s-practice-manifest`(`labs/`·`scripts/`, 구현 예정) — CSI 교체·스냅샷·Velero 리허설

### 선택 문서 (막힐 때·심화 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| PVC·RWO 장애 진단 | [storage/01-02](../../../08_cloud/docs/kubernetes/storage/01-02.PVC%20장애%20진단.md) | RWO `Multi-Attach` 교착, 용량 확장(`FileSystemResizePending`), 공유 NFS 사용률 착시를 점검할 때 |
| Attach 정체 현장 진단 | [operations/03-03](../../../08_cloud/docs/kubernetes/operations/03-03.kubectl%20debug·ephemeral%20container·볼륨%20attach%20장애%20진단.md) | `FailedMount` 없이 멈춘 `ContainerCreating` 파드와 강제 Detach 전 무결성 확인을 보강할 때 |
| DB Operator 백업 | [mariadb-operator/Backup·Restore](../../../05_data/docs/mariadb-operator/Backup·Restore.md) | 논리·물리 DB 백업 CR 과 스토리지 수준 스냅샷·Velero 백업의 정합성 경계를 비교할 때 |
| OS NFSv4 서버·권한 | [filesystem/02-01](../../../02_os/docs/filesystem/02-01.NFSv4·exports·마운트.md) | `/etc/exports` 스쿼시 옵션, `idmapd`, `mount.nfs` 위임과 `ESTALE` 원인을 호스트 층에서 볼 때 |
| 인접 K8s 트랙 | [k8s-cluster-gitops](../k8s-cluster-gitops/goal.md) · [k8s-multicluster-control](../k8s-multicluster-control/goal.md) · [k8s-ops-advanced](../k8s-ops-advanced/goal.md) | RWO 기초, CAPI 멀티클러스터 DR 통합, Jenkins·Galera 복구 트랙과의 경계를 확인할 때 |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - Kubernetes Persistent Volumes · Volume Snapshots · CSI Volume Cloning
  - Kubernetes Volume Populators (`dataSourceRef`) · Non-Graceful Node Shutdown
  - CSI Specification (`v1.11`·`v1.14`) · `external-snapshotter` · `external-provisioner`
  - `external-attacher` · `csi-driver-nfs` (`v4.13`) Driver Parameters
  - NetApp Trident (`26.10`) ONTAP NAS · Import · Uninstall Docs
  - Velero `v1.19` CSI Snapshot Data Movement · File System Backup · Backup Hooks
  - Velero `v1.19` `node-agent` ConfigMap · Restore Reference
  - Linux `rsync(1)` · `fsfreeze(8)` · `exports(5)` · `iostat(1)` · `pidstat(1)` 매뉴얼
- **실습 환경·저장소**
  - 단기 트랙과 같은 GCP `k8s-cluster` 3VM 단일 기준을 쓴다. `pd-standard` 로 월 ₩50,000 상한 내 1모듈 `apply→완주→destroy` 를 지키고 완료 즉시 고정비 `$0` 에 복귀한다.
  - 실습 매니페스트와 검증 스크립트는 [`k8s-practice-manifest`](https://github.com/scofe97/k8s-practice-manifest)(`labs/`·`scripts/`)에 둔다.
- **제외 범위**
  - RWO Multi-Attach 기초와 `maxSurge: 0` 배포 전략은 [k8s-cluster-gitops](../k8s-cluster-gitops/goal.md) 소관이다.
  - CAPI 워크로드 클러스터 DR 통합은 [k8s-multicluster-control](../k8s-multicluster-control/goal.md) 소관이다.
  - Jenkins `StatefulSet` PVC 롤백과 Galera 5종 장애 복구는 [k8s-ops-advanced](../k8s-ops-advanced/goal.md) 소관이다.
  - 리눅스 호스트 LVM·LUKS·`ENOSPC` 장애는 `os-storage-incident` 트랙 소관이다.
  - 사내 운영 스토리지 직접 조작과 `_digest/` 전량은 제외한다.



## 공부 방식

읽고 끝내지 않는다. 반환 정책 미확인 삭제나 무검증 스냅샷·백업 설정으로 데이터 유실과 서비스 지연을 내는 사고를 막으려고 아래 다섯 단계를 반복한다.

- 예측 먼저: 삭제·교체·스냅샷·단절 실행 전 PV 상태, Finalizer, `VolumeAttachment`, `iowait` 변화를 자답으로 적는다.
- 무손실 이전·롤백 실증: `Retain` 선전환 뒤 병행 `rsync` 와 `SHA-256` 전수 대조, 실패 가정 롤백, 구 CSI 5단계 제거를 완주한다.
- 정합성·Detach 대조 실험: 크래시 대 앱 정합성 스냅샷 복원을 대조하고 노드 강제 단절의 `VolumeAttachment` 정체를 안전 복구한다.
- 부하 계측·격리 복원: Velero `node-agent` 튜닝 전후 `%iowait`·`r_await`·서비스 p99 지연을 실측한다. 격리 네임스페이스 복원으로 정합성도 검증한다.
- 사흘 뒤 블라인드 드릴과 3분 구두 방어로 무손실 교체·스냅샷 정합성·백업 부하 제어 트레이드오프를 점검한다.



## 진행 상태 정본

- `write/_growth/tracks/k8s-storage-migration/STATE.md`



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/k8s-storage-migration/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·구현·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
