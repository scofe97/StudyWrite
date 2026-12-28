# k8s-cluster-gitops 학습 이력

> [STATE.md](STATE.md) 의 8KB 상한 유지를 위해 해소·완료된 세션 상세 기록과 보강 후보 이력을 이곳에 보존한다. 현재 열린 막힘, 지연 검증 대상, 다음 레슨 판단 근거는 [STATE.md](STATE.md) 에만 둔다.



## 2026-12-22 — G1 축 1 Phase 1 예측·대조 (`01-01`·`02-01`)

해소·완료된 G1 축 1 Phase 1 문항 1~6 의 첫 예측, 판정, Phase 2 대조, 설명 효과다.

- **문항 1 (`01-01` 3절 `swap`·`preflight` 경계) — 해소: Phase 2 대조 및 Phase 4 출력 2 독립 정답**
  - 첫 예측: `swap`은 디스크 임시 빌려 쓰기 한 줄만 알고 있어 왜 K8s가 막는지·무슨 문제가 생기는지 모름.
  - 판정: `몰랐던 사실` (`swap` 지연·OOM 예측 불가·`preflight` 경고 뒤 `kubelet` 기본 기동 거부·영구 해제 미인지). 도움받은 응답.
  - Phase 2 대조: `kubeadm` `[WARNING]` 대 기본 `kubelet` 거부, `/etc/fstab`·zram 해제, "200MB 일부 스왑 타협" 질문(`failSwapOn`·`swapBehavior`).
  - 설명 효과: Spring 인메모리 캐시→로컬 파일 비유(`도움됨`).
- **문항 2 (`01-01` 8절 · `02-01` 5절 `cgroup` 드라이버 일치) — 해소: 2차 막힘 뒤 설명·질의응답으로 재진술 완료**
  - 첫 예측: 압박 시 cgroup 제한·검사 문제가 생기고 설치 전 `systemd`로 맞춰야 할 듯하나, 원리와 `cgroupfs` 통일 차이는 모름.
  - 판정: `몰랐던 사실` (이중 cgroup 관리자·two views와 `cgroupfs` 통일 시 호스트 PID 1 `systemd` 유지 미인지). 도움받은 응답(2차 막힘 뒤 설명·질의응답으로 재진술 완료).
  - Phase 2 대조: `containerd` 1.x 대 2.x `config.toml` 표 이름, `kubelet` v1.34+ CRI 자동 감지, 운영 중 변경 불가.
  - 설명 효과: JPA/JDBC 1차 캐시 비유(`부분 도움`), DB 직접 커넥션 대 공용 API 어댑터 비유(`도움됨`).
- **문항 3 (`01-01` 2절 커널 모듈·`sysctl`) — 부분 해소: 원리 이해, 영구화·L2/L3 이월은 [STATE.md](STATE.md) 에서 추적**
  - 첫 예측: `ip_forward = 0`이면 가상 인터페이스로 못 넘길 것 같으나, 재부팅 영구 방법과 `br_netfilter` 선택 차이는 모름.
  - 판정: `일치`(핵심 원인) + `몰랐던 사실`(`sysctl` 영구화·`br_netfilter` 부작용·L2 브리지 통과 경계). 도움받은 응답.
  - Phase 2 대조: `sysctl --system` 뒤 `/etc/sysctl.conf` 덮어쓰기 주의, v1.28→v1.33+ 변화, `libvirt` 브리지 VM 차단 근거.
  - 축 3 이월: 같은 서브넷 L2 브리지 대 Calico L3 배선, `conntrack`·DNAT 실전 패킷 경로는 축 3에서 정본 대조.
  - 설명 효과: L2 스위치 대 L3 라우터 대비(`도움됨`, 단 L2 단독 통과 실전 예시는 축 3 패킷 실습에서 보강 필요).
- **문항 4 (`01-01` 7절 디스크·`/var/lib` 파티션·축출) — 부분 해소: 기본 원인·해결 일치, `evictionHard` 0 초기화 지연 검증 대기**
  - 첫 예측: 100% 차면 시스템이 멈추므로 임계치에서 미리 축출하며, SSOT인 `etcd`는 로그·이미지와 분리해야 가용성을 지킴.
  - 판정: `일치`(핵심 원인·해결, 독립 응답) + `몰랐던 사실`(조건 변경 `inode` 고갈 — `FD` 초과와 혼동).
  - Phase 2 대조: 리눅스 기본 하드 축출 임계값 5종(재정의 시 미명시값 0 초기화 주의), `df -i` `inode`, XFS `ftype=1`(`d_type`).
  - 설명 효과: `FD`(열린 파일 핸들) 대 `inode`(파일시스템 보관표) 대비 제시.
- **문항 5 (`02-01` 1~3절 CRI 경계·네 도구 비교) — 해소: Phase 2 대조 및 Phase 4 문항 1 독립 통과**
  - 첫 예측: Pod는 별개 격리 환경이라 `containerd`가 못 읽는 줄 알았음. `kubectl` 추측, `ctr` 비교는 모름.
  - 판정: `잘못 알던 인과`(`containerd` 미인식이 아니라 Docker 별도 소켓·`ctr`의 `default` 대 `k8s.io` 네임스페이스 차이). 도움받은 응답.
  - Phase 2 대조: `dockershim` v1.24 제거 대 `containerd-shim`, `/etc/crictl.yaml` 명시 이유, 네 도구 소켓·네임스페이스 표.
  - 설명 효과: PostgreSQL 대 MySQL(소켓)·`public` 대 `k8s` 스키마(네임스페이스) 비유(`도움됨`).
- **문항 6 (`02-01` 4~5절 `pause` 분리 관측·`crictl` 한계) — 해소: Phase 2 대조 및 이해 완료 확인**
  - 첫 예측: `pause`는 `initContainer`처럼 쓰고 바로 내려가는 줄 알았음. `crictl runp` 삭제도 자체 종료로 추측.
  - 판정: `잘못 알던 인과`(`pause` 상시 실행·CRI `ListPodSandbox` 대 `ListContainers` 분리, `kubelet`의 API 서버 미등록 객체 자동 삭제). 도움받은 응답.
  - Phase 2 대조: `pause` 수명과 `crictl pods`/`ps -a` 분리, kind 실측(0.5초 정지·33초 삭제), `02-01` 6절 런타임 중지 시 진단(`systemctl`·`conmon`).
  - Phase 2 보강 점검: `01-01` 4절 시간 동기화(`chrony`·인증서 유효시각), 6절 `nc` 도달 3분기(`timed out`·`refused`·`No route`).
  - 설명 효과: 중앙 DB(SSOT) 동기화 에이전트 비유(`도움됨` — API 서버 경유 등록 인과 직접 도출).



## 2026-12-23 — G1 축 1 Phase 2 보강 후보 (`01-01`·`02-01`, 별도 보강 창 이관)

Phase 2 대조 중 발견한 정본 문서 보강 후보 3건이다. 트랙 상태 파일에서 분리해 별도 보강 창으로 이관했다.

- **보강 후보 1 (`02-01` 도입·2절)** — 별도 보강 창 이관
  - `Pod 샌드박스` 용어가 도입·2절에서 먼저 등장하지만 실제 의미 설명은 4절에 있어 초반에 개념이 끊김.
- **보강 후보 2 (`02-01` 1절·6절)** — 별도 보강 창 이관
  - `CRI-O`가 어떤 런타임인지(`containerd` 대안·OpenShift 기본)와 6절 `conmon`이 `containerd`의 `containerd-shim`에 대응한다는 안내 부재.
- **보강 후보 3 (`01-01` 7절)** — 별도 보강 창 이관
  - `/var/lib/kubelet`·`/var/log` 분리 시 `nodefs` 감시 사각지대 1줄 보강(XFS `ftype`·`whiteout` 상세는 별도 파일시스템/overlayfs 문서 링크로 분리 검토).



## 2026-12-23 — G1 축 1 Phase 4 검증 (`01-01`·`02-01` 당일 전체 자답 3문항)

당일 즉시 자답 상세 평가 기록이다. 막힌 축의 다음 세션 지연 검증 2문항은 [STATE.md](STATE.md) 에 열린 항목으로 남아 있다.

- **평가 대상·시점**: G1 축 1 당일 전체 자답 3문항 중 2막힘(2026-12-23 즉시 자답, 사용자 추가 요청 완주 → ZPD `기본 → 입문`).
- **문항 1 (`02-01` 틀린 주장 반박)**: 통과. `ctr` `default` 대 `k8s.io`, `crictl ps -a` 샌드박스 제외 독립 정답. `crictl pods` `STATE: Ready`와 `Exited`는 되묻기 뒤 보완.
- **문항 2 (`01-01` 7절 `evictionHard` 설정 반박)**: 막힘. 최초 응답은 방향 반대 추정(`?` 표기, 고확신 오답 아님). 1단계 인용 힌트 뒤 나머지 4종 0 초기화·축출 미동작 인과 도출.
- **문항 3 (`01-01` 2·3·6절 장애 진단)**: 막힘. 출력 2(`swap` `/etc/fstab`·`sysctl` 파일 영구화 원리) 독립 정답. 출력 1(`nc` `timed out` 차단 판별)은 최초 모름 → 1단계 힌트 뒤 도출.
- **확신도·설명 효과**: 고확신 오답 없음. 가장 자신 없는 대목으로 `nc` `timed out` 차단·`sysctl` 영구화 지정(`pause`는 이해 완료). 100GB·20GB 수치·아파트/관리인·JPA 구현체 비유(`도움됨`).



## 2026-12-23 — 축 2 Phase 1 진행

축 1 지연 검증 1문항과 축 2 Phase 1 문항 1~3 실제 진행 기록이다. 문항 3 해결(`etcd` 먼 리전 지연)·한 줄 정리와 문항 4·5(`network/02-01`)는 다음 세션에서 이어 간다.

### 축 1 지연 검증
- **문항 1 (`01-01` 6절 `nc` `timed out` 대 `Connection refused`) — 통과**: 최초 독립 자답 통과다(`?` 없음, 고확신 오답 없음). `Connection refused` 는 서버 도달 후 거절, `timed out` 은 무응답·방화벽 DROP 의심으로 `192.0.2.10:9443` 우선 점검을 도출했다. 곁질문으로 `tcpdump` SYN 도착 위치(앞단 VPC 방화벽 대 호스트 방화벽)와 VPC 방화벽 대 `NetworkPolicy` 차이를 해소했다.
- **문항 2 (`01-01` 7절 `evictionHard` 0 초기화) — 보류**: 곁질문 2회 연속으로 보류했다. `01-01` 2절 `sysctl` `/etc/sysctl.conf` 덮어쓰기와 함께 미검증 이월하며, 1문항만 평가해 `level`·`last_verified`·`blocked_count` 는 유지했다.

### 축 2 Phase 1 예측·토론
- **문항 1 (`01-05` 1~2절 API 단일 진입점·L4·SAN·외부 LB 대 VIP+HAProxy) — 완료**
  - 첫 예측: 원인(`kubeconfig` `server:` 1개 제약)과 해결(앞단 로드밸런서), 외부 LB SPOF·VIP 전환 단절은 `일치`였다. L4 통과 시 `kubectl` 이 마스터 `apiserver.crt` SAN 을 대조하는 방향은 `몰랐던 사실`(도움받음)이었다. VIP 는 1대만 일하고 2대가 논다는 추측은 `잘못 알던 인과`(도움받음)로 `keepalived`·`HAProxy` 공존·`eth0` 직접 장착·스플릿 브레인 토론으로 교정했다.
  - 설명 효과: TLS 핸드셰이크·SAN 4단계 흐름도, L7 대 L4 인증서 위치 대비, VIP(`eth0` 장착) 대 `ClusterIP`(`iptables`) 대비, `kubectl` HTTPS 클라이언트 비유가 모두 `도움됨`이었다.
- **문항 2 (`01-05` 2~3절 외부 LB 장애 경계·마스터 로컬 부품·`HAProxy` `check` 대 `/readyz`) — 완료**
  - 첫 예측: 외부 `kubectl` 끊김·이미 뜬 Spring 파드 생존·`HAProxy` 단순 TCP `check` 대 `GET /readyz` 는 `일치`였다. 내부 API 호출 파드 끊김 추측은 `잘못 알던 인과`로 `default/kubernetes` `ClusterIP` 전제 뒤 자답했다. 마스터 `scheduler`·`controller-manager` VIP 추측은 `몰랐던 사실`(도움받음)로 자기 노드 로컬 `kube-apiserver` 직접 연결을 정리했고, 한 줄 정리에서 워커 `kubelet`(외부 LB) 대 마스터 로컬 부품 구분을 스스로 교정했다.
  - 설명 효과: 같은 방 옆자리 동료 비유와 Spring `/actuator/health/readiness` 대비가 `도움됨`이었다.
- **문항 3 (`production-kubernetes/02-01` 3~4절 `etcd` 고가용성 배치) — 진행 중**
  - 첫 예측: 원인(AZ 2곳 2+1 정전 시 과반 정족수 2표 미달)은 `일치`(독립 정답)였다. 비교(통합=합의 없음·SPOF, 2차 추론에서 워커 200대=etcd 200대 오해)는 `잘못 알던 인과`(도움받음)로 `etcd` 3~5대 고정과 자원 경합 분리 설명을 마쳤다.
  - 미완료: 해결(`etcd` 먼 리전 RTT 지연·`100ms`/`1000ms` 제약)과 한 줄 정리는 다음 세션에서 이어 간다.
- **문항 4·5 (`network/02-01` `bind9`·Split DNS·`CoreDNS`) — 미진행**: 2026-12-23 21:08 이후 AI 출력 턴 깨짐(자문자답)으로 건너뛴 내역은 전량 무효 처리했으며 다음 세션에서 처음부터 진행한다.
- **보강 후보**: Phase 2 대조 미진입으로 이번 세션 신규 보강 후보는 없다.



## 2026-12-24 — 축 1 지연 검증 잔여·축 2 Phase 1 이어서

남은 축 1 지연 검증 1문항과 축 2 Phase 1 문항 3 마무리 기록이다.

### 축 1 지연 검증 잔여
- **문항 2 (`01-01` 7절 `evictionHard` 0 초기화) — 통과**: 최초 독립 자답 통과(`?` 없음, 고확신 오답 없음). 항목 하나라도 커스텀 지정 시 나머지 기본값이 모두 초기화되므로 유지할 기본값도 함께 적어야 함을 정확히 도출했다. 1문항만 평가해 `level`·`last_verified`·`blocked_count` 는 유지했다. 남은 미검증은 `01-01` 2절 `/etc/sysctl.conf` 덮어쓰기 1건이다.

### 축 2 Phase 1 문항 3 마무리 (`production-kubernetes/02-01` 3~4절)
- **문항 3 (`etcd` 고가용성 배치) — 완료(`도움받음`, 재질문 대상)**
  - 첫 예측·판정: 원인(AZ 2곳 `2+1` 정전 과반 미달) `일치`(독립 정답). 해결(먼 리전 RTT 지연)은 하트비트·합의 지연 증가까지 예측했고 리더 재선출 흔들림은 보충했다. 배치 첫 예측은 "같은 AZ 몰빵"(`잘못 알던 인과` — 건물·전원 분리 설명 뒤 한 리전 안 3개 AZ `1+1+1` 자력 도출), 평균 RTT 측정과 하트비트·선출 타임아웃 조정은 자력 도출했다. 비교(통합 대 전용)는 한 줄 정리에서도 "컨트롤 플레인 200대·`etcd` 10대" 오해가 재발(`잘못 알던 인과`, 도움받음)해 바로 되말하게 하지 않고 `도움받음` 으로 닫아 Phase 1 끝 재질문 대상으로 올렸다.
  - 설명 효과: 한 리전 내 물리적 건물·전원 분리 대비(`도움됨`), `kube-apiserver` 수평 확장 대 `etcd` 3~5대 고정·Spring API/RDS 분리 비유(`도움됨`).
- **문항 4 (`network/02-01` 1~3절 `/etc/hosts`·단일 DNS·Split DNS·`bind9` `forward only`) — 완료(`도움받음`, 재질문 대상)**
  - 첫 예측·판정: `/etc/hosts` 수동 동기화는 `일치`(Pod 미공유는 `몰랐던 사실`), 단일 DNS 전환은 외부 마비를 놓쳤다(`잘못 알던 인과` — 장애 장면 뒤 자력 도출). 해결(Split DNS)과 비교(`forward first` 대 `only`)는 `일치`(독립 정답)였다. 한 줄 정리에서 PC 분기와 `bind9` `forwarders` 를 혼동해 흐름도 설명 후 `도움받음` 으로 닫았다.
  - 설명 효과: PC Split DNS 분기 대 `bind9` `forward only`/`first` 흐름도 및 macOS·Linux 설정 코드(`도움됨`).
- **문항 5 (`network/02-01` 4~5절 `CoreDNS` 상위 DNS 실패 전파·스텁 도메인) — 완료(`도움받음`, 재질문 대상)**
  - 첫 예측·판정: `max_fails 2` 가 `NXDOMAIN` 서버를 못 빼는 이유는 1차 모름(`몰랐던 사실`)이었다. `HTTP 404` 대 타임아웃 전제 뒤 2차 모름(흐름 요청)으로 흐름도 설명 후 `도움받음` 으로 닫았다.
  - 설명 효과: CoreDNS 타임아웃 대 `NXDOMAIN` 생존 판정·스텁 도메인 분리 흐름도(`도움됨` — 재질문 독립 정답).

### 축 2 Phase 1 마무리 재질문
- **재질문 1 (문항 3 `etcd` 3~5대 고정·전용 배치) — 통과**: 워커 250대 확장 시 `etcd` 3~5대 홀수 고정·전용 머신 분리·`kube-apiserver` 독립 증설을 혼자 도출했다(컨트롤 플레인 자체는 3~5대 소수 유지 보충).
- **재질문 2 (문항 4 `bind9` 이중화·Split DNS) — 부분 통과(`도움받음` 유지)**: 사내·공개망 분리는 잡았으나 VPN 단절 시 외부 인터넷 마비 인과는 미언급했다. 다음 검증 출제 입력으로 유지한다.
- **재질문 3 (문항 5 CoreDNS `max_fails`·`Corefile` 분리) — 통과**: 물리적 통신 오류 대 논리적 응답 코드(`REFUSED`·`NXDOMAIN`) 구분과 `.:53` 외부 전용·사내 스텁 도메인 분리를 독립 도출했다.

### 축 2 Phase 2 원문 대조·보강 후보 (2026-12-24)
- **원문 대조 완료**: 전체 판정 표(이견 없음) 뒤 2항목 단위 3호흡으로 `01-05` §1~§3, `production-kubernetes/02-01` §3~§4, `network/02-01` §1~§5 원문 인용 대조를 마쳤다. 추가 곁질문(`/readyz` `z-pages`, `ServiceAccount` 개요, `mode tcp` 블록 안 `option httpchk` 별도 TLS 연결)도 해소했다.
- **최우선 출제 입력(Phase 4·다음 지연 검증)**:
  - 1순위: `network/02-01` §1·§3 (`bind9` 이중화에도 VPN 단절 시 Split DNS 필요 · PC 분기 대 `forwarders`)
  - 2순위: `01-05` §1·§2 (L4 SAN · VIP+HAProxy 분산 · 내부 파드 `ClusterIP` · 마스터 로컬 API)
  - 3순위: `production-kubernetes/02-01` §3·§4 (한 리전 3 AZ · `etcd` 3~5대·전용 분리 · `external` 선언 한계)
  - 4순위: `network/02-01` §4 (CoreDNS `max_fails` 통신 오류 대 응답 코드 · 스텁 도메인)
- **보강 후보(노트 미수정, 기록만)**:
  - 보강 후보: `network/02-01` §2 `forwarders` 와 외부 이름 전달 — Split DNS 설정 PC 는 외부 질의를 `bind9` 로 보내지 않는다는 경계 1줄 안내.
  - `01-05`·`production-kubernetes/02-01` 은 전제 본문 기재 확인으로 신규 보강 후보 없음.

### 축 2 Phase 4 세션 끝 1문항 (2026-12-24)
- **평가 대상·시점**: G1 축 2 세션 끝 1문항 중 0막힘(2026-12-24 당일 즉시 자답 — 당일 1문항이라 `level`·`last_verified`·`blocked_count` 유지).
- **문항 1 (`01-05` §1 L4 도메인 추가 `x509` 반박) — 통과**: 최초 독립 자답(`?` 없음, 고확신 오답 없음)이다. L4 는 TLS 를 통과시키므로 마스터 인증서 SAN 에 도메인을 넣어야 함을 도출했다.
- **확신도·다음 검증 입력**: 학습자가 가장 자신 없는 대목으로 **CoreDNS (`network/02-01` §4)** 를 지정해 `STATE.md` 의 `오늘 막힌 축` 1순위로 올렸다.



## 2026-12-24 — G1 축 3 첫머리 검증 및 Phase 1~4

### 축 2 첫머리 검증 (당일 2문항)
- **문항 1 (`network/02-01` §4 CoreDNS `max_fails`·스텁 도메인) — 부분 막힘**: `max_fails 2` 가 통신 오류만 세고 `REFUSED` 는 생존 판정해 50% 실패하는 인과는 독립 통과했다. `Corefile` 블록 분리는 최초 응답에서 모름(고확신 오답 없음) 뒤 되묻기 1회로 `corp.internal:53`·`.:53` 분리를 도출했다. 다음날 지연 검증 대상으로 유지한다.
- **문항 2 (`network/02-01` §1·§3 Split DNS VPN 단절) — 통과**: 최초 독립 자답 통과다(`?` 없음, 고확신 오답 없음). VPN 단절·차단 시 사내 `bind9` 미도달로 외부 공개망까지 마비되므로 분리해야 함을 도출했다.

### 축 3 Phase 1 문항별 기록
- **문항 1 (`networking/02-01` §1~§4 · `04-02` §2 · `03-02` §5 포트 보안·VXLAN·3대 CNI) — 보류 뒤 재질문 통과**
  - 첫 예측: (원인) 가상 Pod IP 인식 불가로 추측했고 포트 보안은 몰랐다(1차 모름 뒤 DB 방화벽 전제로 도출했다). (해결) Masquerade 덮어쓰기로 추측했으나 원본 IP 소실 반례 뒤 캡슐화를 도출했다. (비교) 포트 보안 해제의 위험은 잡았으나 TCP/UDP 포트와 VIF 를 일부 혼동했다. Flannel 제외·Calico 선택은 일치했으나 Cilium 은 기능이 많아 느릴 것이라 추측했다.
  - 판정: `몰랐던 사실`(포트 보안·IP 프로토콜 4번)과 `잘못 알던 인과`(Masquerade 혼동·Cilium 성능 반대 추측)다. 도움받은 응답이며 곁질문 2회 연속으로 한 줄 정리는 보류했다.
  - 보강 후보: 없음(정본에 해당 전제 기재 확인).
  - 설명 효과: DB 방화벽 관리자 IP 사칭 전제(`도움됨`), Masquerade 대 캡슐화 패킷 비교(`도움됨`), VXLAN 50B 대 IP-in-IP 20B 비교(`도움됨`).
- **문항 2 (`networking/02-01` §5 VXLAN 오버레이 MTU 계산·반영 시점) — 완료**
  - 첫 예측: (원인) 언더레이 1500 에 VXLAN 50B 가 붙어 MTU 를 넘는다고 독립 도출했다(`ping` ICMP·PMTUD 도 능동 연결했다). (해결) OpenStack 1450 망에서 1400 수치는 떠올렸으나 노드 1400·파드 1450 으로 방향을 혼동했다. 기존 파드 반영은 1차 모름 뒤 `CNI ADD` 전제로 재시작을 도출했다. (비교) IP-in-IP 1430 과 대용량 이득은 독립 도출했고 한 줄 정리를 통과했다.
  - 판정: 원인·비교 `일치`다. 해결은 `잘못 알던 인과`(안팎 방향 혼동)와 `몰랐던 사실`(기존 파드 재시작)이며 도움받은 응답이다.
  - 보강 후보: 없음(정본에 해당 전제 기재 확인).
  - 설명 효과: 물리 스위치 1500·VM 1450·Pod 1400 겹상자 도식(`도움됨`), `CNI ADD` Spring 기동 시 설정 로드 비유(`도움됨`).
- **문항 3 (`04-02` §3~§4 · 축 1 이월 L2/Calico L3·`kube-proxy` `DNAT`·`conntrack`·쏠림) — 완료(`도움받음`, 재질문 대상)**
  - 첫 예측: (원인) 가상 IP·내부 규칙은 잡았으나 노드 IP 변환과 Pod↔Pod SNAT 으로 혼동했다(3대역 표·`conntrack` 그림으로 정리했다). (해결) `75:25` 쏠림에서 연결 수 기반 분산(`IPVS lc`)을 자력 도출했고, HTTP/2 반례 뒤 L7 프록시 요청 단위 분산을 도출했다. (비교) `iptables` 순차 조회 병목과 `nftables` 전환은 `일치`했다. 한 줄 정리에서 `DNAT`·`conntrack` 은 통과했으나 L7 역할을 `lc` 와 다시 혼동해 Phase 1 끝 재질문으로 올렸다.
  - 판정: 원인 `잘못 알던 인과`(노드 IP 변환·SNAT 혼동), 해결 부분 `일치`·`몰랐던 사실`, 비교 `일치`다. 도움받은 응답이다.
  - 보강 후보: `04-02` §4 — L2 브리지(`docker0`)와 Calico L3(`cali*`·`proxy_arp`) 한 장 좌우 비교 도식.
  - 설명 효과: 3개 IP 대역 표(`도움됨`), 콜센터 ARS 체인·`conntrack` 메모장·Spring Keep-Alive 풀 비유(`도움됨`), HTTP/2 Stream 대 WebSocket 대비(`도움됨`).
- **문항 4 (`11-02` 외부 노출 `NodePort`·`LoadBalancer`·`externalTrafficPolicy`) — 완료**
  - 첫 예측: (원인) 응답을 노드 A 로 되돌리려 출발지를 노드 A IP 로 바꾼다고 독립 도출했다(`일치`). (해결) `Local` 은 자기 노드 파드로만 보내 SNAT 없이 고객 IP 를 보존한다고 독립 도출했다(`일치`). (비교) 노드 C 33개 유실·노드 A 각 11개·노드 B 33개(3배 불균등)를 독립 계산했고 한 줄 정리를 통과했다.
  - 판정: 원인·해결·비교 전부 `일치`다(독립 응답).
  - 보강 후보: 없음(정본에 해당 전제 기재 확인).
  - 설명 효과: 3노드 100요청 수치 표·`Cluster` 2단계 결정(`33/33/33 → 25%씩`) 설명(`도움됨`).
- **문항 5 (`proxy/02-02`·`01-08`·`networking/03-01` 앞단 L4 대 L7·내부 컨트롤러 3후보) — 완료**
  - 첫 예측: (원인) 앞단 L7 Nginx 중복 종료 시 인증서 이중 관리·오버헤드를 짚고 L4 패스스루 분리를 독립 도출했다(`일치`). (비교) `ingress-nginx` 은퇴 배제·Gateway API 기본 선택은 `일치`했다. Istio 사용 시 무조건 클래식 API 를 쓴다고 추측한 경계만 보충했고 한 줄 정리를 통과했다.
  - 판정: 원인 `일치`(독립 응답), 비교 부분 `일치`·`몰랐던 사실`(Istio 의 Gateway API 기본 지원 경계)이다.
  - 보강 후보: 없음(정본에 해당 전제 기재 확인).
  - 설명 효과: 경로 A(단순 NodePort, G1) 대 경로 B(진입 컨트롤러 경유, G3) 2줄 흐름도(`도움됨`).

### 축 3 Phase 1 마무리 재질문 (2026-12-27)
- **재질문 1 (문항 1 포트 보안·Calico VXLAN·3대 CNI 비교) — 1차 도움받음 뒤 재확인 통과**: 1차 재질문에서 Flannel·BGP·Cilium 근거가 흐려 4줄 정리 및 BGP 상세 흐름도 보충 뒤 한 턴 간격을 두었다. 새 장면(아키텍처 리뷰 4개 제안 기각) 재확인에서 4개 근거를 모두 독립 도출했다. 최초 1차 재질문 막힘 이력을 반영해 다음 검증 우선 후보에 유지한다.
- **재질문 2 (문항 3 gRPC 단일 연결 `IPVS lc` 대 L7 프록시) — 통과**: HTTP/2 멀티플렉싱 단일 연결에서 `IPVS lc` 도 연결 단위(L4)라 한계가 있고, L7 프록시가 연결을 종단해 요청 단위로 나눠 준다는 경계를 독립 도출했다.

### 축 3 Phase 2 원문 대조·보강 후보 (2026-12-27)
- **원문 대조 완료**: 전체 판정 표에 이견이 없었다. 2항목 단위 3호흡으로 `networking/02-01`, `04-02`, `11-02`, `proxy/02-02`·`01-08`, `networking/03-01` 원문 인용 대조를 마쳤다.
- **최우선 출제 입력 (Phase 4·다음 지연 검증)**:
  - 1순위: `networking/02-01` §1~§4 · `04-02` §2 (포트 보안 anti-spoofing · Pod↔Pod 캡슐화 대 Masquerade · `CrossSubnet` 함정 · 3대 CNI 비교)
  - 2순위: `networking/02-01` §5 (이중 VXLAN 안팎 MTU `1450 → Pod 1400` · 변경 후 기존 Pod 롤링 재시작)
  - 3순위: `04-02` §3~§4 (`ClusterIP` → 실제 Pod IP `DNAT` · `conntrack` 자동 역변환 · `IPVS lc` 대 L7 프록시 구분)
  - 4순위: `networking/03-01` §1 (Istio 의 Gateway API 기본 지원 · `VirtualService`·`HTTPRoute` 혼용 금지)
- **보강 후보 (노트 미수정, 기록만)**:
  - 보강 후보: `04-02` §4 — L2 브리지(`docker0`)와 Calico L3(`cali*`·`proxy_arp`) 한 장 좌우 비교 도식.
  - `networking/02-01`·`11-02`·`proxy/02-02`·`networking/03-01` 은 전제 본문 기재 확인으로 신규 보강 후보 없음.

### 축 3 Phase 4 세션 끝 1문항 (2026-12-27)
- **평가 대상·시점**: G1 축 3 세션 끝 1문항 중 1막힘이다(2026-12-27 당일 즉시 자답). 당일 1문항이라 `level`·`last_verified`·`blocked_count` 는 유지했다.
- **문항 1 (`networking/02-01` §4 `CrossSubnet` 포트 보안) — 막힘**: 최초 독립 응답은 `UDP 4789` 차단 오추정이었다(`?`/불확실 어조, 고확신 오답 아님). 1단계 원문 인용 힌트 뒤 같은 서브넷 미캡슐화·포트 보안 차단 원인은 도달했다. 해결 2가지(`vxlanMode: Always`·`allowed-address-pairs`)는 미도달해 정답을 공개했다.
- **확신도·다음 검증 입력**: 학습자가 내일 가장 자신 없는 대목으로 **이중 VXLAN MTU·기존 Pod 재시작**과 **Calico L3·`kube-proxy` `DNAT`/`conntrack`·L7 분산**을 지정했다. `CrossSubnet` 과 함께 `STATE.md` 의 `오늘 막힌 축` 에 올렸다.
- **설명 효과**: OpenStack 가상 랜카드 포트 구멍 비유·ARP 스푸핑 1줄 풀이(`도움됨`).



## 12-27 축 3 지연 검증

- **평가 대상·시점**: G1 축 3 첫머리 지연 검증 2문항 중 1막힘이다. ZPD `입문` 유지, `last_verified: 2026-12-27`, `blocked_count: 1`이다.
- **문항 1 (`networking/02-01` §4)**: 부분 막힘이다. 원인(동일 서브넷 VXLAN 생략)과 `allowed-address-pairs` 방향은 통과했다. 권한 없을 때 `vxlanMode: Always` 는 되묻기 1회로 도달했다(고확신 오답 아님).
- **문항 2 (`networking/02-01` §5)**: 독립 통과다(`?` 없음). VXLAN 50B 계산(`1460 → 1410`)과 기존 Pod 롤링 재시작을 정확히 도출했다.
- **설명 방식·효과**: CNI `ADD` 시점 커널 `net_device.mtu` 기록과 `10-calico.conflist` 갱신 경계를 Spring Bean 로드에 대비해 설명했다(효과 `모름`).



## 12-27 G1 3VM 실습

GCP 3VM(`lab-bastion`·`lab-master`·`lab-worker-1`, Ubuntu 24.04.5 LTS, 커널 `7.0.0-1022-gcp`) 위 G1 Phase 3 실측 기록이다. 자동 종료 타이머는 `16:00 UTC`(`01:00 KST`)로 맞췄다.

- **구축 완료 (`bastion`)**: `bind9 9.18` 포트 53 공존과 `zz-lab-split-dns.conf` 를 구성했다. `HAProxy 2.8` 은 `:6443`(`GET /readyz`)·`:80`·`:8404/stats` 로 세웠다.
- **구축 완료 (노드·클러스터)**: `containerd 2.2.1`(`SystemdCgroup=true`), `crictl 1.35.0`, K8s `v1.35.12`(`apt-mark hold`)를 깔았다. `kubeadm init --control-plane-endpoint="api.lab.internal:6443"` 뒤 `Calico v3.33.1` VXLAN `Always` 를 올렸다.
- **프리플라이트 적발**: 학습자가 `/etc/sysctl.d/60-gce-network-security.conf` 의 `ip_forward=0` 을 발견해 `99-k8s.conf` 로 우회했다. `10-map-count.conf`(`1048576`) 하향 덮어쓰기도 막았다.
- **깨뜨리기 1 (`systemd-resolved`)**: `99-` 가 `gce-` 보다 앞이라 `bind9` 재기동 뒤 `169.254.169.254` 에 고착됐다. `zz-lab-split-dns.conf` 빈 `DNS=` 초기화로 해소했다.
- **깨뜨리기 2 (CoreDNS)**: 기본 `Corefile` 에서 `t1~t10.apps.lab.internal` 9/10 `NXDOMAIN` 실패를 재현했다. `lab.internal:53` 스텁 도메인 분리 뒤 10/10 통과했다.
- **깨뜨리기 3 (SNAT·MTU)**: `demo-web` `Cluster` 동일 노드 SNAT(`10.200.0.30`) 대 `Local`(`10.200.0.10`)을 실측했다. 초기 `mtu 1500` `calico-system` Pod 4개는 롤링 재시작해 `1410` 으로 통일했다.
- **깨뜨리기 4 (HAProxy 중지)**: 약 50초 중지 시 기본 `kubectl` 거절과 워커 Lease 지수 백오프 실패(`NotReady`)가 발생했다. K8s v1.35 `NodeMonitorGracePeriod` 기본값은 `50s`(랩 설정 미덤프)다. 마스터 로컬 부품(`10.200.0.20:6443`)과 Pod 통신은 생존했고 복구 뒤 `Ready` 로 돌아왔다.
- **네트워크 베이스라인**: `ens4` MTU `1460` → Pod MTU `1410` · TCP MSS `1370` 이다. 타 노드 Pod RTT 는 `0.745/0.852/1.039ms`(손실 0%), `tcpdump udp 4789` 로 `vni 4096` 겉봉투·속편지를 확인했다.
- **리소스·N-1 실측**: `conntrack` 은 마스터 `623/131072`·워커 `113/131072`, `iptables nat` 은 `109`/`113`줄이다. RAM 은 마스터 `1,441/3,908Mi`, 워커 `1,109/15,985Mi`, bastion `517/1,959Mi` 다. N-1 시 `coredns`·`calico-apiserver` 는 toleration 으로 `lab-master` 이동 가능하나 `demo-web` 등 일반 앱은 `Pending` 인 SPOF 를 적발했다.
- **산출물·G1 완료 (2026-12-28)**: 곁일 브리프 산출물 5건(`scripts/g1-*.sh` 4종·`labs/g1-cluster-baseline.md`) 작성과 교차 검증을 마쳤다(커밋 보류).
- **3분 구두 방어 (API 이름 고정)**: 단일 마스터 종속·로컬 직결·Pod 통신 생존은 통과했다. `bind9` 이름 번역 대 `HAProxy` 분산 역할과 SAN·워커 `NotReady` 실측을 보강했다.
- **3분 구두 방어 (Calico VXLAN)**: Flannel 정책 부재·BGP 포트 보안 제약·Cilium 러닝 커브를 독립 설명했다. `1460→1410` MTU 계산과 기존 Pod 재시작도 통과했다.
- **이력서 시나리오 발전 포인트**:
  1. API 엔드포인트 이름 고정(`api.lab.internal:6443`) 및 HAProxy 중지 장애 시 로컬 컨트롤 플레인 생존 대 워커 `NotReady` 경계 실측.
  2. GCP `ens4` MTU `1460` 위 Calico VXLAN(`1410`·TCP MSS `1370`·RTT `0.852ms`) 검증 및 설치 직후 `mtu 1500` 초기 Pod 4개 적발·롤링 통일.
  3. 호스트 `systemd-resolved` `99-`<`gce-` 고착(`zz-` 빈 `DNS=` 해소)과 클러스터 CoreDNS 9/10 `NXDOMAIN`(스텁 도메인 분리 해소) 2중 Split DNS 함정 해결.



## 12-28 G1 축 3 지연 검증

- **평가**: 지연 검증 2문항 중 0막힘(고확신 오답 없음). ZPD `입문 → 기본`, `blocked_count: 0`.
- **문항 1 (`networking/02-01` §4)**: 독립 통과. 서브넷·Pod CIDR 분리와 `vxlanMode: Always` 를 도출했다.
- **문항 2 (`04-02` §3~§4)**: 독립 통과. HTTP/2 TCP 유지 쏠림, `nftables` 한계, L7 프록시 필요를 도출했다.
- **확장·브리프**: `conntrack` 5-tuple·L7 1:N 도식 해소(`도움됨`). 정본 5편 점검 브리프를 메인에 전달했다.
- **G2 이력 분리**: 산문 상한(15,000자) 유지를 위해 G2 기록은 [STATE-history-g2.md](STATE-history-g2.md) 로 나눴다.
