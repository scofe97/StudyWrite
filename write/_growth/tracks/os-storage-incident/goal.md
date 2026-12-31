# 리눅스 스토리지·부팅 장애

> [상위 방향](../../goal.md)(변하지 않는 근본)을 리눅스 디스크 고갈·LVM·LUKS2 부팅 장애와 NFSv4·시계 드리프트 복합 RCA 에 적용한 트랙이다.

## 일정

- **예상 기간**: 14d (2주)
- **실제 진행**: 착수 대기 (-)
- **보관 위치**: 완료 후 `write/_growth/tracks/completed/os-storage-incident/` 으로 이동



## 최종 목표

- `df -h` 여유에도 쓰기가 거부되는 `ENOSPC` 6경로와 컨테이너 로그·볼륨 점유 구조를 설명한다.
- GPT·LVM 온라인 확장·스냅샷 복원과 `dm-crypt`/LUKS2 키 회전·부팅 마운트 가드레일을 구현한다.
- NFSv4 `exports`·권한·`ESTALE` 과 `chrony` 시계 오차 복합 장애를 1분 내 계층 분리해 진단·복구한다.
- 전후 실측 지표와 `fio` 지연 기준선을 남기고 「증상 → 계층 → 첫 확인 명령」 런북으로 3분 구두 방어한다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1** | 1주차 전반 (+4d) | - | **가짜 여유 용량(`ENOSPC`) 6경로·컨테이너 디스크 점유 RCA**: 리눅스 VM(로컬 OrbStack VM 또는 GCP 1VM)에 `df -h` 여유에도 `ENOSPC` 가 나는 6경로 시드를 심는다. 대상은 `ext4` `inode` 고갈, `unlink` 열린 FD 잔존, 마운트 가림, `ext4` 5% 예약 블록(`uid=1000` 실패 대 `root` 통과), `fs.inotify.max_user_watches` 비디스크 한도, Docker 익명 볼륨·`*-json.log` 와 `kubelet` 컨테이너 로그 회전 추월이다. `df -h`·`df -i`·`du -xh`·`lsof -nP +L1`·비재귀 `mount --bind`·`tune2fs -l`·`sysctl`·`docker system df` 순으로 1분 내 원인을 이진 분리한다. 대량 소형 파일은 `rm -rf *`(`E2BIG`) 대신 `find -delete`·`xargs -0` 으로 정리한다. 서비스 무중단 회수(`SIGHUP` 재개방·로그 전용 `O_TRUNC`, DB FD 절단 금지)를 검증한다. `daemon.json` 로그 상한(`max-size`·`max-file`), `logrotate`, `KubeletConfiguration` 회전 4설정(`containerLogMaxSize`·`containerLogMaxFiles`·`containerLogMaxWorkers`·`containerLogMonitorInterval`)을 가드레일로 적용한다. 동일 부하에서 적용 전후 가용 블록·`IFree` 회수량, 디스크 점유 상한 수렴치, 서비스 오류·데이터 유실 `0`건을 실측하고 3분 구두 방어를 마친다. |
| **G2** | 1주차 후반~2주차 전반 (+9d) | - | **무중단 LVM 온라인 확장·LUKS2 키 회전·부팅 중단 방어**: 루프백·추가 디스크 VM 에 용량 확장 미반영, 스냅샷 무효화, `emergency.target` 부팅 중단, 드롭인 덮어쓰기 장애를 재현한다. `parted -s` GPT 파티션 생성 뒤 LVM 온라인 확장(`pvcreate`→`vgextend`→`lvextend -r`, `-r` 누락 시 `xfs_growfs`·`resize2fs` 차이)을 실측한다. `ext4` 오프라인 축소 순서(`umount`→`e2fsck -f`→`lvreduce -r`)와 XFS 축소 불가 제약을 대조한다. LVM CoW 스냅샷 고갈(`lvs` `Attr` `I` 무효화), XFS `ro,nouuid` 마운트, `lvconvert --merge` 지연 병합 복원을 검증한다. `dm-crypt`/LUKS2 볼륨을 생성해 `luksHeaderBackup` 분리 헤더 사전 검증, `luksAddKey`·`luksChangeKey`·`luksKillSlot` 회전, `reencrypt` 경계를 실측한다. `/etc/crypttab` 과 `/etc/fstab` 의 `noauto,nofail` 쌍 누락 부팅 실패를 재현하고 `findmnt --verify`·`mount -a` 사전 검증을 통과시킨다. `*.d/` 드롭인 우선순위 역전(`99-` 대 영문 벤더 파일·`zz-` 처방)과 `.bak` 잔류(`staticPodPath`·`sudoers.d` `0440`)를 재현해 `systemd-analyze cat-config --tldr`·`visudo -c` 로 교정한다. 선택 대조로 ZFS 스냅샷·`zpool scrub` 체크섬 복구 경계를 정리한다. ZFS 대조에서는 `recordsize` 불일치로 생기는 RMW(읽기-수정-쓰기) 쓰기 증폭도 함께 점검한다. 전후 다운타임, `sha256sum` 무결성 불일치 `0`건, 부팅 실패 `0`건을 실측하고 3분 구두 방어를 마친다. |
| **G3** | 2주차 후반 (+14d) | - | **NFSv4 권한·`ESTALE`·시계 드리프트 복합 장애와 런북 마감**: NFSv4 공유와 시계 오차가 겹친 환경에서 전역 쓰기 개방, `nobody`·`EACCES` 착시, `hard` 대 `soft`·`ESTALE`, TLS/토큰 인증 실패를 재현한다. `/etc/exports.d/*.exports` 공백 오타(`<world>` `rw` 개방)를 `exportfs -v` 로 적발하고 `exportfs -rav` 로 봉합한다. `root_squash`(`EACCES`)와 `nfs4_disable_idmapping`·`/etc/idmapd.conf` `Domain` 불일치(`nobody` 착시)를 `stat -c '%u:%g'` 로 분리한다. 서버 경로 재생성 `ESTALE` 복구와 단절 시 `hard`(`TASK_KILLABLE` `D` 상태) 대 `soft`(`EIO` 데이터 손상 위험)를 대조한다. `/etc/fstab` 에 `_netdev,nofail,x-systemd.automount` 가드레일을 적용해 서버 미응답 재부팅 통과를 확인한다. `chrony` 시계 오차를 주입해 `chronyc sources`·`tracking`(Stratum·`Reach`·오프셋·`Skew`)을 판독하고 `makestep 1.0 3`(`slew` 대 `step`)·`rtcsync` 로 TLS/토큰 검증 실패를 해소한다. `fio` 4K 랜덤 읽기·쓰기 IOPS 와 p95·p99 지연 기준선(일반 볼륨 대 `dm-crypt` 대 NFSv4)을 실측한다. OpenZFS `fio` 대조 시에는 `2.2.x` 이하의 `O_DIRECT` 무시로 생기는 ARC 캐시 착시도 판별한다. 「증상 → 계층 → 첫 확인 명령」 런북, 전후 정량 지표 표, 커리어 발전 메모와 3분 구두 방어를 마친 뒤 실습 VM·임시 디스크를 정리해 잔존 리소스 `0`건을 확인한다. |



## 학습 문서·자료

트랙의 모든 문서를 다 읽지 않는다. 단계별 필수 정본을 먼저 소화하고 선택 문서는 막히거나 보강이 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본)

- **1단계 · 가짜 여유 용량(`ENOSPC`) 6경로·컨테이너 디스크 점유 RCA (G1)**
  - [filesystem/03-03](../../../02_os/docs/filesystem/03-03.inode·예약%20블록·ENOSPC%20원인%20모델.md) — `ENOSPC` 6경로, `ext4`·`XFS` `inode`, `df`·`du` 괴리, `ARG_MAX`·비디스크 한도
  - [docker/01-01](../../../08_cloud/docs/docker/01-01.Docker%20디스크%20점유%20구조와%20볼륨·로그·캐시%20정리.md) — `/var/lib/docker` 5대 점유 주체, 익명 볼륨·`*-json.log` 진단과 `daemon.json` 상한
  - [kubernetes/operations/03-06](../../../08_cloud/docs/kubernetes/operations/03-06.컨테이너%20로그·kubelet%20로그%20회전.md) — `/var/log/pods`·CRI 형식, `kubelet` 회전 4설정, 수집기 추월·FD 점유
- **2단계 · 무중단 LVM 확장·LUKS2 키 회전·부팅·드롭인 방어 (G2)**
  - [filesystem/03-01](../../../02_os/docs/filesystem/03-01.로컬%20파일시스템·파티셔닝·LVM.md) — 로컬 파일시스템 4종, GPT·`parted`·`fstab`, LVM 확장·축소·스냅샷 복원
  - [filesystem/04-01](../../../02_os/docs/filesystem/04-01.dm-crypt·LUKS·crypttab.md) — `dm-crypt`·LUKS2 키 슬롯, 헤더 백업, `crypttab`·`fstab` 부팅 복호화
  - [filesystem/01-03](../../../02_os/docs/filesystem/01-03.드롭인%20설정%20계층·사전순%20병합.md) — 3계층 동명 마스킹, ASCII `99-` 대 `zz-`, 확장자 필터와 `.bak` 잔류 사고
- **3단계 · NFSv4·`ESTALE`·시계 드리프트 복합 장애와 런북 마감 (G3)**
  - [filesystem/02-01](../../../02_os/docs/filesystem/02-01.NFSv4·exports·마운트.md) — NFSv4 단일 포트, `exports` 공백 함정, 스쿼시·`idmap`, `hard`·`soft`·`ESTALE`
  - [network/06-03](../../../02_os/docs/network/06-03.NTP·chrony·시계%20동기화.md) — 커널 시계·RTC 11분 모드, `chrony` `slew` 대 `step`·`makestep`, `chronyc` 진단
  - `k8s-practice-manifest` `labs/os-storage-incident/` (구현 예정) — 장애 시드·검증 스크립트와 스토리지·부팅 런북

### 선택 문서 (막힐 때·심화 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| ZFS 스냅샷·체크섬 대조 | [filesystem/03-02](../../../02_os/docs/filesystem/03-02.ZFS%20풀·RAIDZ·스냅샷·암호화.md) | LVM+ext4/XFS 다계층 구성과 ZFS 통합 풀·`zpool scrub` 복구·네이티브 암호화 경계를 비교할 때 |
| OpenZFS 성능·Direct I/O | [filesystem/03-04](../../../02_os/docs/filesystem/03-04.OpenZFS%20recordsize·압축·Direct%20IO.md) | `recordsize` 불일치 RMW 쓰기 증폭, LZ4 조기 중단, `O_DIRECT` 무시와 ARC 캐시 착시를 확인할 때 |
| NFSv4.1 stateid 경합 | [filesystem/02-02](../../../02_os/docs/filesystem/02-02.NFSv4.1%20stateid·OPEN-CLOSE%20경합.md) | `stateid`·`OPEN/CLOSE` 경합과 커널 `5*HZ` 대기를 `nfs4_*` tracepoint·패킷으로 진단할 때 |
| FHS·systemd 배치 기초 | [filesystem/01-01](../../../02_os/docs/filesystem/01-01.FHS와%20불변%20OS%20—%20파일을%20어디에%20두는가.md) · [filesystem/01-02](../../../02_os/docs/filesystem/01-02.systemd%20단위%20파일은%20어디에%20있고%20어떻게%20켜지는가.md) | `/srv`·`/var/lib`·`/usr` 불변 배치와 systemd 단위 파일 4경로(`FragmentPath`)가 헷갈릴 때 |
| 스토리지·시간 명령 시트 | [lvm](../../../02_os/docs/cmd/storage/lvm.md) · [parted·fstab](../../../02_os/docs/cmd/storage/parted·fstab.md) · [fio](../../../02_os/docs/cmd/storage/fio.md) · [df·du](../../../02_os/docs/cmd/storage/df·du.md) · [timedatectl·chronyc·hwclock](../../../02_os/docs/cmd/time/timedatectl·chronyc·hwclock.md) | LVM·`parted`·`fio`·`df`/`du`·`chronyc` 세부 옵션과 종료 코드를 바로 조회할 때 |
| 로그·FD·커널 한도 보조 | [lsof](../../../02_os/docs/cmd/resource/lsof.md) · [logrotate](../../../02_os/docs/cmd/service/logrotate.md) · [sysctl](../../../02_os/docs/cmd/sysinfo/sysctl.md) · [learning-modern-linux/05-02](../../../02_os/book/learning-modern-linux/05-02.키울%20때는%20아래%20층부터%20줄일%20때는%20위%20층부터.md) | 열린 삭제 FD 회수, `logrotate` 경계, `fs.inotify` 한도 조정, `emergency` 복구를 보강할 때 |
| K8s 스토리지·축출·런북 | [kubernetes/scheduling/01-01](../../../08_cloud/docs/kubernetes/scheduling/01-01.노드%20압박%20축출·디스크%20관리.md) · [kubernetes/storage/01-01](../../../08_cloud/docs/kubernetes/storage/01-01.NFS%20CSI·PVC%20수명·불변성.md) · [kubernetes/storage/01-02](../../../08_cloud/docs/kubernetes/storage/01-02.PVC%20장애%20진단.md) · [incident-management/01-02](../../../06_observability/docs/incident-management/01-02.런북.md) | `kubelet` `inodesFree` 축출, 공유 NFS `statfs` 경보 착시, 표준 런북 서식을 대조할 때 |
| 인접 트랙 경계 | [os-kernel-perf](../os-kernel-perf/goal.md) · [k8s-cluster-gitops](../k8s-cluster-gitops/goal.md) | 커널 CPU·메모리 꼬리 지연 RCA 와 K8s RWO Multi-Attach 장애 경계를 대조할 때 |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - Linux man-pages (`statfs(2)`·`unlink(2)`·`execve(2)`·`inotify(7)`·`fstab(5)`·`mount(8)`)
  - NFS·시간 표준: `exports(5)`·`nfs(5)` · RFC 7530/8881(NFSv4/v4.1) · RFC 5905(NTP)
  - `e2fsprogs`(`mke2fs`·`tune2fs`·`resize2fs`) · `xfsprogs`(`mkfs.xfs`·`xfs_growfs`)
  - `lvm2`(`lvextend`·`lvreduce`·`lvconvert`) · `chrony` 4.9 Docs(`chrony.conf`·`chronyc`)
  - `cryptsetup` 매뉴얼·FAQ(LUKS2·`reencrypt`) · systemd(`crypttab`·`systemd-analyze`)
  - Docker Engine Storage·Logging Docs · Kubernetes `KubeletConfiguration` v1beta1
- **실습 환경·저장소**
  - 기본 환경: 로컬 OrbStack 리눅스 VM(Ubuntu 26.04 또는 Rocky 9, 루프백 디스크 4개)에서 `$0` 으로 G1~G3 을 1차 실측한다.
  - 부팅 실패(`crypttab`·`fstab`)와 NFSv4 2노드 분리는 필요 시 GCP 1~2VM(`pd-standard`)에 띄운다. 완주 즉시 `terraform destroy` 해 고정비 `$0` 에 복귀한다(월 ₩50,000 상한).
  - 실습 시드·검증 스크립트·런북은 `k8s-practice-manifest` `labs/os-storage-incident/` (구현 예정)에 둔다.
- **제외 범위**
  - K8s CSI 드라이버 교체·`VolumeSnapshot`·Velero 백업은 `k8s-storage-migration` 소관이다.
  - 커널 CPU·메모리 꼬리 지연과 eBPF 프로파일링은 [os-kernel-perf](../os-kernel-perf/goal.md) 소관이다.
  - K8s RWO Multi-Attach 와 `kubeadm` 클러스터 장애 시험은 [k8s-cluster-gitops](../k8s-cluster-gitops/goal.md) 소관이다.
  - 고객사 운영 서버 직접 실행과 `_digest/` 전량은 제외한다.



## 공부 방식

읽고 끝내지 않는다. 무작정 디스크를 증설하거나 `mkfs`·`lvreduce` 를 강행해 데이터 손실과 부팅 불가를 내는 사고를 막으려 아래 단계를 반복한다.

- 예측 먼저: 시드 장애가 어느 커널 관문에서 거부되고 어떤 복구 순서가 비가역 손상을 부르는지 자답으로 적는다.
- 기준선·전후 실측: 조치 전 `df`·`lvs`·`luksDump`·`exportfs -v`·`chronyc`·`fio` 값을 적는다. 조치 뒤 같은 조건으로 재측정해 전후를 비교한다.
- 사전 검증 가드레일: `findmnt --verify`·`mount -a`·`visudo -c` 를 먼저 통과시킨다. `luksHeaderBackup` 분리 헤더 시험 없이 재부팅하지 않는다.
- 증상 역색인: `ENOSPC` 6경로, XFS `nouuid`, `ESTALE`, `chrony` 분기를 첫 확인 명령과 정본 절에 묶는다.
- 사흘 뒤 블라인드 드릴과 3분 구두 방어·커리어 발전 메모로 스토리지·부팅 장애 서사와 정량 성과를 마감한다.



## 진행 상태 정본

- `write/_growth/tracks/os-storage-incident/STATE.md`



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/os-storage-incident/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·구현·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
