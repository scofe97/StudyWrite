# 커널·cgroup 꼬리 지연 RCA

> [상위 방향](../../goal.md)(변하지 않는 근본)을 cgroup v2·PSI·OverlayFS·eBPF 기반 커널 꼬리 지연 RCA 에 적용한 트랙이다.

## 일정

- **예상 기간**: 21d (3주)
- **실제 진행**: 착수 대기 (-)
- **보관 위치**: 완료 후 `write/_growth/tracks/completed/os-kernel-perf/` 으로 이동



## 최종 목표

- 평균 활용률이 숨기는 꼬리 지연을 Coordinated Omission 제거와 PSI·`cgroup v2` 카운터로 설명한다.
- `Exit 137` 3원인(OOM·유예 만료 `SIGKILL`·Liveness 실패)을 분리 판별한다. 우아한 종료 정합화로 `502`·비정상 종료 `0`건을 구현한다.
- OverlayFS copy-up·I/O 경합을 최소 컨테이너 `/proc` 역추적으로 좁힌다. 호스트 `strace`·`perf`·`bpftrace` 로 병목을 특정해 해소한다.
- Grafana Pyroscope 연속 프로파일링과 4단계 커널 진단 루틴을 통합해 전후 정량 지표 표와 3분 구두 방어로 마감한다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1** | 1주차 전반 (+5d) | - | **Coordinated Omission 제거와 CPU CFS 스로틀링 RCA**: 대시보드 평균 CPU `40%` 인데 p99 꼬리 지연이 수 배~10배 튀는 멀티스레드 장애를 리눅스 VM(OrbStack 또는 GCP 1VM)에 재현한다. 동일 정지·스로틀 구간에 Closed-loop 과 Open-loop 부하 생성기(`wrk2 -R` 또는 k6 `constant-arrival-rate`)를 걸어 Coordinated Omission 에 따른 p99 왜곡 폭을 정량 대조한다. `cgroup v2` `cpu.max` 멀티스레드 비작업보존 스로틀링(`cpu.stat` `nr_throttled`·`throttled_usec`)과 cgroup `cpu.pressure`(PSI `some`·`full`)·`/proc/stat` `steal` 을 대조해 호스트 과밀과 컨테이너 상한을 분리 확정한다. CPU quota(`limits.cpu`)·`cpu.max.burst` 또는 JVM GC·워커 스레드 수 조정으로 스로틀링 원인을 교정한다. 동일 도착률(`RPS`)·실행 시간 조건에서 조정 전후 `nr_throttled / nr_periods` 비율, `throttled_usec`, PSI `full avg10`, Open-loop p95·p99 지연과 오류율 `0%` 를 실측하고 3분 구두 방어를 마친다. |
| **G2** | 1주차 후반~2주차 전반 (+11d) | - | **`Exit 137` 3원인 분기와 메모리·Swap 우회 진단**: 힙 그래프는 평평한데 파드가 간헐적으로 `Exit 137` 로 죽고 배포마다 `502` 가 튀는 복합 시나리오를 로컬 `kind` 또는 GCP `k8s-cluster` 에 구성한다. 3원인을 개별 시드로 주입한다. 첫째 `cgroup v2` `memory.max` 와 `memory.swap.max`(기본 `max` 우회 지연 대 `0` 즉시 OOM)에서 JVM Off-heap·네이티브 메모리와 회수 가능 페이지 캐시(`memory.stat` `anon` 대 `file`)를 분리한다. 둘째 `terminationGracePeriodSeconds` 만료 `SIGKILL` 과 셋째 Liveness Probe 실패(`Unhealthy`→`Killing`)를 `kubectl describe`(`State`·`Last State`)·`Events`·`memory.events`(`oom_kill`)·`dmesg`(`CONSTRAINT_MEMCG` 대 `CONSTRAINT_NONE`)·`/proc/pressure/memory` 로 분리 판별한다. PID 1 `SIGTERM` 전달, `preStop` 대기, `EndpointSlice` 전파 정합화, `MaxRAMPercentage`·`startupProbe` 분리를 가드레일로 적용한다. 지속 Open-loop 부하 하 롤링 업데이트와 메모리 부하 재실행에서 `502` `0`건, 의도치 않은 `Exit 137` `0`건, `oom_kill` `0`건을 실측하고 3분 구두 방어를 마친다. |
| **G3** | 3주차 전반 (+16d) | - | **OverlayFS copy-up·I/O 병목과 도구 없는 컨테이너 `/proc`·eBPF 진단**: 잦은 파일 수정·임시 파일 생성으로 OverlayFS copy-up·페이지 캐시 복제(`mincore`)·디스크 I/O 경합이 겹치고 `ss`·`lsof` 가 없는 최소 컨테이너에서 병목 프로세스가 숨는 상황을 재현한다. 컨테이너 안에서 `/proc/net/tcp`(리틀 엔디안 IP·16진 포트·소켓 `inode`)와 `/proc/<pid>/fd/*`·`/proc/<pid>/status`·`/proc/<pid>/wchan` 만으로 포트 소유 PID 와 `D` 상태 대기 함수를 역추적한다. 호스트 측에서 `strace`(오버헤드 경계 인지·`-c`/`-e trace=%file`)·`perf record/report`(99Hz CPU 샘플링)·`bpftrace`(`tracepoint:syscalls` 지연 히스토그램·OverlayFS `ovl_copy_up` 추적)로 병목 시스템콜과 커널 지연을 특정한다. 쓰기 경로를 OverlayFS 쓰기 계층에서 `emptyDir` 또는 전용 볼륨으로 분리한다. 동일 쓰기 워크로드에서 분리 전후 copy-up 횟수, `/proc/pressure/io` `full avg10`, `iostat -x` `w_await`·`bpftrace` 쓰기 지연 p99 감소 폭과 부작용 `0`건을 실측하고 3분 구두 방어를 마친다. |
| **G4** | 3주차 후반 (+21d) | - | **Grafana Pyroscope 연속 프로파일링 연계와 4단계 커널 진단 루틴 마감**: Grafana Pyroscope 와 Grafana Alloy(`pyroscope.ebpf` 커널·네이티브 CPU 스택 대 언어 SDK·`pprof` 힙·할당·락)를 띄워 CPU·메모리·Lock 플레임그래프와 Diff Flamegraph 를 수집한다. PSI·cgroup 카운터·`bpftrace` 커널 지연 관측을 Pyroscope 플레임그래프 핫스팟과 교차 대조해 튜닝 전후 코드·커널 병목 해소를 검증한다. 4단계 커널 성능 진단 루틴(활용률 맹점→PSI→cgroup/`procfs`→`perf`/`bpftrace`/Pyroscope)과 전후 정량 지표 표, 커리어 발전 메모를 정리하고 3분 구두 방어를 마친다. 로컬 `kind`·OrbStack 임시 리소스 또는 GCP VM(`terraform destroy`)을 정리해 잔존 리소스·고정비 `$0` 을 확인한다. |



## 학습 문서·자료

트랙의 모든 문서를 다 읽지 않는다. 단계별 필수 정본을 먼저 소화하고 선택 문서는 막히거나 보강이 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본)

- **1단계 · Coordinated Omission 제거와 CPU CFS 스로틀링 RCA (G1)**
  - [performance/01-01](../../../02_os/docs/performance/01-01.Coordinated%20Omission과%20꼬리%20지연%20측정.md) — Coordinated Omission, Open-Loop 대 Closed-Loop, HdrHistogram·백분위수 합산
  - [kernel/01-01](../../../02_os/docs/kernel/01-01.cgroup%20v2.md) — cgroup v2 트리, `cpu.max` 스로틀링, `memory.max`·`swap.max` OOM 실측
  - [kernel/05-01](../../../02_os/docs/kernel/05-01.Linux%20PSI와%20procfs%20커널%20관측%20인터페이스.md) — 활용률 맹점, PSI `some`·`full`·`systemd-oomd`, 전역 `/proc` 와 소켓·`D` 상태 역추적
- **2단계 · `Exit 137` 3원인 분기와 메모리·Swap 우회 진단 (G2)**
  - [kubernetes/workloads/02-02](../../../08_cloud/docs/kubernetes/workloads/02-02.Pod%20종료%20코드·Graceful%20Shutdown·비정상%20종료%20진단.md) — 종료 코드·`Exit 137` 3원인·`preStop`·우아한 종료
- **3단계 · OverlayFS copy-up·I/O 병목과 `/proc`·eBPF 진단 (G3)**
  - [kernel/02-03](../../../02_os/docs/kernel/02-03.OverlayFS%20구조·VFS%20스태킹·커널%20제약.md) — `ovl_inode` 페이지 캐시 공유, copy-up·`metacopy`, `workdir`·`mount(2)` 커널 제약
  - [cmd/kernel/strace·perf·bpftrace](../../../02_os/docs/cmd/kernel/strace·perf·bpftrace.md) — `strace`·`perf`·`bpftrace` 계층 선택, 오버헤드 경계, 지연 히스토그램 실측
- **4단계 · Grafana Pyroscope 연계와 4단계 커널 진단 루틴 마감 (G4)**
  - [lgtm/02-04](../../../06_observability/docs/lgtm/02-04.Grafana%20Pyroscope.md) — 지속적 프로파일링, Alloy eBPF 대 언어 SDK·`pprof`, Diff Flamegraph·스팬 연동
  - `k8s-practice-manifest` `labs/os-kernel-perf/` (구현 예정) — 커널·cgroup 장애 시드와 측정 스크립트

### 선택 문서 (막힐 때·심화 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| cgroup 위임·네임스페이스·OverlayFS 심화 | [kernel/01-02](../../../02_os/docs/kernel/01-02.cgroup%20v2%20위임·rootless%20자원%20제한.md) · [kernel/02-02](../../../02_os/docs/kernel/02-02.OverlayFS·idmapped%20mount%20—%20Netflix%20사례.md) · [kernel/04-01](../../../02_os/docs/kernel/04-01.namespace%208종·구조·시스템%20콜.md) · [kernel/04-02](../../../02_os/docs/kernel/04-02.user%20namespace·UID%20매핑·rootless.md) | rootless cgroup 위임, idmapped mount 락 경합, PID·마운트·user 네임스페이스 경계를 확인할 때 |
| JVM 컨테이너 OOM·Off-heap 사례 | [kubernetes/workloads/02-01](../../../08_cloud/docs/kubernetes/workloads/02-01.OOMKilled%20사례%20—%20Endowus%20Rebalance%20서비스.md) · [jvm/01-05](../../../01_language/book/Inside%20the%20Java%20Virtual%20Machine%20JVM%20Advanced%20Features%20and%20Best%20Practices/ch02_automatic-memory-management/01-05.실전%20—%20Docker%20컨테이너%20네이티브%20메모리와%20OOMKilled.md) | JVM 힙이 평평한데 RSS·Off-heap 증가로 `OOMKilled` 가 나는 원인을 파고들 때 |
| `perf`·eBPF·USE 방법론 원전 | [systems-performance/13-01](../../../02_os/book/systems-performance/13-01.perf%20—%20개요·서브커맨드·원라이너.md) · [systems-performance/15-01](../../../02_os/book/systems-performance/15-01.BPF%20—%20개요·BCC%20vs%20bpftrace·BCC.md) · [systems-performance/15-02](../../../02_os/book/systems-performance/15-02.BPF%20—%20bpftrace%20도구·원라이너.md) · [systems-performance/a0-01](../../../02_os/book/systems-performance/a0-01.부록%20—%20USE%20메서드%20체크리스트·sar%20요약.md) | `perf` 원라이너, `bpftrace` 스크립트 패턴, USE 메서드 체크리스트를 보강할 때 |
| K8s 노드 진단·자원 시트 | [kubernetes/operations/03-01](../../../08_cloud/docs/kubernetes/operations/03-01.모니터링%20개요·트러블슈팅%20루틴.md) · [kubernetes/operations/03-03](../../../08_cloud/docs/kubernetes/operations/03-03.kubectl%20debug·ephemeral%20container·볼륨%20attach%20장애%20진단.md) · [iostat](../../../02_os/docs/cmd/resource/iostat.md) · [vmstat](../../../02_os/docs/cmd/resource/vmstat.md) | `kubectl debug node --profile=sysadmin` 진입과 `iostat`·`vmstat` 원천 지표를 교차 확인할 때 |
| 인접 트랙 경계 | [os-storage-incident](../os-storage-incident/goal.md) · [observability-slo](../observability-slo/goal.md) · [k8s-resilience-mesh](../k8s-resilience-mesh/goal.md) · [archive/os-virtualization](../archive/os-virtualization/goal.md) | 스토리지·부팅 장애, LGTM·SLO 구축, k6·Chaos Mesh GameDay, 런타임 구현과의 경계를 대조할 때 |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - Linux Kernel Docs (`cgroup-v2.rst`·`sched-bwc.rst`·`psi.rst`·`proc.rst`·`overlayfs.rst`)
  - Gil Tene `wrk2`·`HdrHistogram` README · Dean & Barroso 「The Tail at Scale」 (CACM 2013)
  - `strace(1)` · `perf(1)` · `bpftrace(8)` 공식 매뉴얼
  - Grafana Pyroscope Docs (`pyroscope.ebpf`·`scrape`·Diff Flamegraph)
  - OpenTelemetry Profiles Spec · Kubernetes Docs (`Pod Lifecycle`·`Termination`·`Probes`)
- **실습 환경·저장소**
  - 기본 환경: 로컬 OrbStack Ubuntu VM(cgroup v2·`stress-ng`·`bpftrace`·`perf`·`wrk2`)에서 `$0` 으로 실측한다. G2·G4 는 `kind`·Pyroscope 를 병행한다.
  - PMU 카운터나 멀티노드 `EndpointSlice` 지연 검증이 필요하면 GCP 1~3VM(`pd-standard`)에 띄운다. 측정 직후 `terraform destroy` 해 고정비 `$0` 에 복귀한다(월 ₩50,000 상한).
  - 실습 시드·`bpftrace`·Pyroscope 매니페스트는 `k8s-practice-manifest` 에 둔다. 경로는 `labs/os-kernel-perf/` (구현 예정)이다.
- **제외 범위**
  - LGTM 구축·SLI/SLO·4등급 QoS 기본 전환은 [observability-slo](../observability-slo/goal.md) 소관이다.
  - k6 포화 곡선·Chaos Mesh GameDay 는 [k8s-resilience-mesh](../k8s-resilience-mesh/goal.md) 소관이다.
  - `minirun`/`minivm` 런타임 구현은 [archive/os-virtualization](../archive/os-virtualization/goal.md) 소관이다.
  - `ENOSPC`·LVM·LUKS2·NFSv4·`chrony` 스토리지·부팅 장애는 [os-storage-incident](../os-storage-incident/goal.md) 소관이다.
  - 고객사 운영 환경 직접 프로브 부착과 `_digest/` 전량은 제외한다.



## 공부 방식

읽고 끝내지 않는다. 평균 CPU·힙 그래프만 보고 원인을 오판하거나 운영 프로세스에 무턱대고 `strace` 를 붙여 2차 지연을 내는 실수를 막으려고 아래 다섯 단계를 반복한다.

- 예측 먼저: 부하·제한 조건을 바꿀 때 PSI, `cpu.stat`, `memory.events`, p99 중 어느 지표가 먼저 튈지 가설을 적는다.
- 측정 왜곡 제거: 모든 지연 실측은 Closed-loop 과 Open-loop 결과를 나란히 찍고 동일 도착률·워밍업·표본 수를 고정한다.
- 4단계 관측 사다리: 활용률 맹점 → PSI → cgroup/`procfs` → `perf`·`bpftrace`·Pyroscope 순으로 좁힌다. 오버헤드가 낮은 계층부터 내려간다.
- 전후 정량 대조: 튜닝·격리 적용 전후 스로틀링 비율, `Exit 137`·`502` 건수, I/O 지연 히스토그램을 같은 조건으로 재측정한다.
- 사흘 뒤 블라인드 드릴과 3분 구두 방어·커리어 발전 메모로 커널 RCA 서사와 정량 근거를 마감한다.



## 진행 상태 정본

- `write/_growth/tracks/os-kernel-perf/STATE.md`



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/os-kernel-perf/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·구현·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
