# 가상화·OVS·샌드박스 진단

> [상위 방향](../../goal.md)(변하지 않는 근본)을 VM 전원·라이브 마이그레이션의 쿠버네티스 영향, 가상 네트워크·OVS 사각지대 추적, 컨테이너 샌드박싱 격리·오버헤드 진단에 적용한 보조 트랙이다.

## 일정

- **예상 기간**: 14d (2주)
- **실제 진행**: 착수 대기 (-)
- **보관 위치**: 완료 후 `write/_growth/tracks/completed/os-virt-netpath/` 으로 이동



## 최종 목표

- `libvirt` `running` 상태와 게스트 OS 준비 괴리를 설명한다. Pre-copy·Post-copy 정지 구간이 노드 lease·`etcd`·L2 GARP 에 미치는 영향도 짚는다.
- `TUN/TAP`·`veth`·`Linux Bridge`·OVS(`br-int`)·VXLAN/Geneve 경로를 진단한다. 호스트 `tcpdump` 사각지대를 넘어 드롭 계층을 추적·복구한다.
- 비신뢰 워크로드를 gVisor(`runsc`) 또는 Kata Containers `RuntimeClass` 로 격리한다. `podOverhead`·지연·eBPF 제약을 `runc` 대비 실측해 3분 방어한다.



## 단계 목표

| 단계 | 목표 기한 | 완료일 | 달성 기준 |
|---|---|---|---|
| **G1** | 1주차 전반 (+5d) | - | **VM 라이브 마이그레이션이 K8s 노드·`etcd` 에 미치는 장애 진단**: KVM·`libvirt` 환경(또는 로컬 리눅스 VM 시뮬레이션)에서 `virsh start` 직후 `running (booted)` 상태와 게스트 OS 준비 괴리, 격리망 `169.254.169.254` `cloud-init` 지연(EC2 기본 `timeout 50s`·`max_wait 120s`, VNC `console=tty0 console=ttyS0` 정지 오인)을 재현한다. 불변 `domain UUID` 기준 `virsh domstate --reason`·직렬 콘솔(`virsh console --safe`)·`qemu-ga`(`virsh guestinfo`)로 OS 준비를 판별하고 `NoCloud`(`ds=nocloud`)·`ConfigDrive` 로 폐쇄망 지연을 제거한다. 전원 제어 4종(`shutdown`·`destroy`·`reboot`·`reset`)을 비교하고 사전 `virsh event <UUID> reboot` 구독과 `/proc/sys/kernel/random/boot_id` 전후 대조로 재부팅을 실증한다. Pre-copy 쓰기 부하(`dirty rate`) 정지 구간이 쿠버네티스 노드 lease(`40s`·`node-monitor-grace-period 50s`), `etcd` 선출 시한(`1000ms`), L2 RARP/GARP 갱신과 `kvm-clock` 에 미치는 영향을 `virsh hypervisor-cpu-compare`·`virsh domdirtyrate-calc --seconds 10 --mode=dirty-bitmap`·`virsh domjobinfo` 와 `kubectl drain` 비교로 정리한다. `NoCloud` 부팅 단축·`boot_id` 실증 `100%` 와 컨트롤 플레인 1대 순차 이전·팔로워 우선·Post-copy 금지 런북을 완성하고 3분 구두 방어한다. |
| **G2** | 1주차 후반~2주차 전반 (+10d) | - | **TUN/TAP·Linux Bridge·OVS·VXLAN `tcpdump` 사각지대 추적**: `veth`→`Linux Bridge`→OVS(`br-int` `state DOWN` 정상 판별 포함)→VXLAN/Geneve(RFC 7348 `UDP 4789` 대 리눅스 모듈 기본 `UDP 8472` 불일치)·포트 보안(anti-spoofing) 타 노드 Pod 차단·오버레이 MTU 단편화 블랙홀(`50B`·가변 TLV) 장애를 재현한다. 호스트 물리 NIC `eth0` `tcpdump` `0건` 사각지대에서 송신 파드·VM 내부 `eth0` 확인 → 물리 NIC 바깥 `udp port 4789`/`6081` 및 터널 인터페이스 내부 IP 대조 → `ovs-vsctl show`·`ovs-ofctl show br-int`·`ovs-appctl ofproto/trace`·`ovs-tcpdump`·`ovs-dpctl dump-flows`·`bpftool net show` 순서로 드롭 계층을 확정한다. 포트 보안 3해법(오버레이 캡슐화·`allowed-address-pairs`·포트 보안 해제 금지 경계)과 `dstport 4789` 정렬·Pod MTU 산정(`언더레이 MTU - 50B`)으로 복구한다. 4종 가상 네트워크 장애 모두 패킷 손실 `0%` 복구와 `ofproto/trace` 최종 출력 액션 일치를 실증하고 3분 구두 방어한다. |
| **G3** | 2주차 후반 (+14d) | - | **멀티테넌트 컨테이너 샌드박싱(gVisor·Kata `RuntimeClass`) 격리와 오버헤드 실측**: 비신뢰 코드 실행 워크로드를 기본 `runc`(공유 커널 `359개` syscall 표면)에서 gVisor(`runsc`, `Systrap`·`Sentry`·`Gofer`/`LISAFS`·`Directfs`) 또는 Kata Containers(`runtime-rs`·`containerd-shim-kata-v2`·`virtio-fs`) `RuntimeClass` 로 격리한다. `overhead.podFixed` 미반영 과할당 축출, Kata 부분 `limits` 누락 시 `0 + overhead_memory` 즉시 `OOMKilled`, 호스트 DaemonSet eBPF(`Tetragon`·`Falco`) 관측 사각지대를 재현한다. `containerd` 런타임 핸들러와 `RuntimeClass`(`handler`·`overhead.podFixed`·`scheduling.nodeSelector`·`tolerations`)를 구성한다. 이어서 `runc` 대비 gVisor(`Directfs` 기본 대 `--directfs=false`)·Kata 의 기동 시간·메모리 오버헤드(`podFixed > overhead_*`)·파일·소켓 syscall 지연·앱 내부 OTel/Micrometer 관측 보완을 정량 비교표로 정리한다. 전 구간 3분 구두 방어와 커리어 발전 메모를 마친 뒤 실습 리소스를 정리해 고정비 `$0` 으로 복귀한다. |



## 학습 문서·자료

트랙의 모든 문서를 다 읽지 않는다. 단계별 필수 정본을 먼저 소화하고 선택 문서는 막히거나 심화가 필요할 때만 열어 본다.

### 필수 문서 (단계별 정본)

- **1단계 · `libvirt`·`virsh` 부팅·전원 제어와 라이브 마이그레이션 (G1)**
  - [virtualization/05-01](../../../02_os/docs/virtualization/05-01.libvirt·virsh%20운영과%20VM%20전원·콘솔·부팅%20준비.md) — `qemu:///system`·UUID·`169.254.169.254` 지연·전원 4종·`boot_id`
  - [virtualization/05-03](../../../02_os/docs/virtualization/05-03.라이브%20마이그레이션과%20쿠버네티스%20노드.md) — Pre-copy·Post-copy·더티 레이트·노드 lease·`etcd` 선출 시한·`drain` 비교
- **2단계 · 가상 네트워크·OVS 사각지대와 포트 보안·오버레이 (G2)**
  - [virtualization/05-04](../../../02_os/docs/virtualization/05-04.가상%20네트워크·TUN-TAP·Linux%20Bridge·OVS%20패킷%20경로.md) — `TUN/TAP`·`veth`·Bridge·OVS Megaflow·`br-int`·`ovs-tcpdump`
  - [kubernetes/networking/02-01](../../../08_cloud/docs/kubernetes/networking/02-01.포트%20보안·CNI%20오버레이%20선택.md) — 하이퍼바이저 포트 보안 차단·`allowed-address-pairs`·Calico 오버레이·MTU 계산
- **3단계 · gVisor·Kata `RuntimeClass` 격리와 오버헤드·관측 경계 (G3)**
  - [virtualization/03-02](../../../02_os/docs/virtualization/03-02.Kata%20Containers·gVisor와%20컨테이너%20샌드박싱.md) — `runc` 한계·gVisor·Kata `runtime-rs`·`podFixed`·eBPF 제약

### 선택 문서 (막힐 때·심화 시 참조)

| 구분 | 문서 | 언제 보나 |
|---|---|---|
| CPU·메모리 가상화 기초 | [virtualization/01-01](../../../02_os/docs/virtualization/01-01.권한%20링·VT-x·AMD-V.md) · [virtualization/01-02](../../../02_os/docs/virtualization/01-02.메모리%20가상화·EPT·NPT.md) | `Ring 0`/`3`·VT-x/AMD-V 권한 전환과 EPT·NPT 2단계 주소 변환이 흔들릴 때 |
| KVM·QEMU·I/O 반가상화 | [virtualization/02-01](../../../02_os/docs/virtualization/02-01.KVM·QEMU%20구조와%20vCPU%20실행%20루프.md) · [virtualization/02-02](../../../02_os/docs/virtualization/02-02.IO%20가상화·virtio·VFIO·SR-IOV.md) | `KVM_GET_DIRTY_LOG` 더티 비트맵, `vhost-net`·`virtio`·`VFIO`·`SR-IOV` 제약을 깊게 볼 때 |
| 경량 VMM·OpenStack 제어 | [virtualization/03-01](../../../02_os/docs/virtualization/03-01.Firecracker·Cloud%20Hypervisor와%20microVM.md) · [virtualization/05-02](../../../02_os/docs/virtualization/05-02.OpenStack%20Nova·libvirt%20제어%20상태%20머신과%20qcow2.md) | Kata 백엔드 VMM(Firecracker·Cloud Hypervisor)이나 Nova 상태 머신·`qcow2` 동작을 대조할 때 |
| 패킷·노드·etcd 진단 보조 | [network/03-01](../../../02_os/docs/network/03-01.무엇을%20보려면%20무엇을%20치는가.md) · [kubernetes/operations/01-02](../../../08_cloud/docs/kubernetes/operations/01-02.노드%20추가·제거.md) · [kubernetes/operations/02-01](../../../08_cloud/docs/kubernetes/operations/02-01.etcd%20헬스·유지보수.md) | 가상 계층 6행 관측 대응표, `kubectl drain` PDB 절차, `etcdctl endpoint status` 판독을 확인할 때 |
| 인접 트랙 경계 | [os-virtualization](../archive/os-virtualization/goal.md) · [k8s-security-cks](../k8s-security-cks/goal.md) · [network-linux-debug](../network-linux-debug/goal.md) | 가상화 이론·직접 구현 아카이브, CKS 실기, OSPF/BGP·`conntrack` 트랙과의 경계를 확인할 때 |

### 1차 원전·제외 범위

- **공식 원전·스펙**
  - `libvirt` Docs(`virsh`·URI·Migration) · QEMU Docs(Pre-copy·Post-copy)
  - OpenStack Nova·Neutron Docs · Linux Kernel Docs(`tuntap`·`bridge`·`kvm`)
  - Open vSwitch Docs(`ovs-tcpdump`·`ofproto/trace`) · RFC 7348(VXLAN) · RFC 8926
  - gVisor Docs(`Sentry`·`Systrap`·`Gofer`·`LISAFS`·`Directfs`)
  - Kata Containers Docs(`runtime-rs`·`virtio-fs`·Overhead Sizing)
  - Kubernetes Docs(`RuntimeClass`·`Pod Overhead`·`Leases`) · `etcd` Docs
- **실습 환경·저장소**
  - G1·G2 는 로컬 KVM·중첩 가상화 VM 또는 GCP 중첩 가상화 단일 VM 에서 재현한다. 월 ₩50,000 상한 내 1모듈 `apply→완주→destroy` 원칙을 지킨다.
  - G3 는 GCP `k8s-cluster` 또는 중첩 KVM 노드에 `runsc`·Kata 를 등록한다. 이어서 `runc` 대비 정량 벤치마크를 실행한다.
  - 실습 XML·OVS·`RuntimeClass` 매니페스트는 `k8s-practice-manifest`(`labs/`·`scripts/`, 구현 예정)에 둔다.
- **제외 범위**
  - CPU·메모리 가상화 이론 심화와 `minirun`·`minivm` 직접 구현은 [os-virtualization](../archive/os-virtualization/goal.md) 소관이다.
  - CKS 6도메인 실기 모의고사와 AppArmor·Falco 훈련은 [k8s-security-cks](../k8s-security-cks/goal.md) 소관이다.
  - OSPF·BGP·`conntrack`·신규 서버 ACL 18랩은 [network-linux-debug](../network-linux-debug/goal.md) 소관이다.



## 공부 방식

읽고 끝내지 않는다. 하이퍼바이저 `running` 상태나 호스트 `tcpdump` `0건` 만 믿고 오진하는 문제를 막으려 아래 루프를 돈다.

- 겉상태 의심: `virsh domstate running` 과 `br-int state DOWN` 의 실제 의미를 분리한다. 호스트 `eth0` 무캡처와 eBPF 시야 한계도 먼저 재현한다.
- 계층별 전용 도구: `virsh domdirtyrate-calc`·`boot_id` 와 `ofproto/trace`·`ovs-tcpdump` 를 직접 실행한다. `RuntimeClass` cgroup 수치도 함께 채집한다.
- 정량 대조표 작성: `drain` 대 라이브 마이그레이션 판정표와 `runc`·gVisor·Kata 기동·메모리·I/O·관측 비교표를 실측 수치로 채운다.
- 사흘 뒤 블라인드 드릴과 3분 구두 방어로 이전 기준·OVS 추적·샌드박스 선택을 검증한다. 완료 즉시 클라우드 리소스를 `terraform destroy` 한다.



## 진행 상태 정본

- `write/_growth/tracks/os-virt-netpath/STATE.md` (착수 시 생성)



## 완료 후기

> 트랙을 마친 뒤 아래 세 항목을 정리한다. 이어서 이 폴더를 `write/_growth/tracks/completed/os-virt-netpath/` 으로 옮긴다.

- **달라진 점**: 시작 전과 비교해 스스로 설명·구현·진단할 수 있게 된 것
- **막혔던 지점과 해법**: 가장 오래 걸린 개념·장애와 돌파한 근거
- **다음 트랙으로 넘길 것**: 남은 과제·재조회 조건·공부 방식 개선점
