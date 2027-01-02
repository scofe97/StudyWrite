---
title: 02_os/docs/filesystem — 디렉터리·설정 계층과 파일시스템
tags: [moc, linux, filesystem, fhs, systemd, drop-in, nfs, ostree, storage]
status: final
related:
  - ../../os-keywords.md
  - ../../README.md
  - ../kernel/README.md
  - ../../book/learning-modern-linux/05-01.%EB%AA%A8%EB%93%A0%20%EA%B2%83%EC%9D%B4%20%ED%8C%8C%EC%9D%BC%EC%9D%B4%EB%9D%BC%EB%8A%94%20%EB%A7%90%EC%9D%80%20%EC%86%90%EC%9E%A1%EC%9D%B4%EA%B0%80%20%ED%95%98%EB%82%98%EB%9D%BC%EB%8A%94%20%EB%9C%BB%EC%9D%B4%EB%8B%A4.md
  - ../../../08_cloud/docs/kubernetes/storage/01-01.NFS%20CSI%C2%B7PVC%20%EC%88%98%EB%AA%85%C2%B7%EB%B6%88%EB%B3%80%EC%84%B1.md
updated: "2027-01-02"
---

# docs/filesystem
---

> 리눅스 디렉터리·설정 계층(`FHS`·`systemd`·`*.d/` 드롭인), 네트워크 파일시스템(`NFSv4`), 로컬 파일시스템·LVM·ZFS, 블록 계층 암호화(`dm-crypt`·`LUKS`), VFS·커널 캐시를 번호 묶음으로 정리합니다. `OverlayFS` 와 `mount propagation` 은 [02_os/docs/kernel/](../kernel/README.md)이 정본입니다.

## 번호별 주제

> 이미 파일이 있는 묶음만 장 번호를 붙이고, 아직 쓰지 않은 주제는 번호 없는 후보 묶음으로 둡니다.

- `01` 디렉터리 배치와 단위·드롭인 설정 계층
  - [01-01.FHS와 불변 OS — 파일을 어디에 두는가](./01-01.FHS%EC%99%80%20%EB%B6%88%EB%B3%80%20OS%20%E2%80%94%20%ED%8C%8C%EC%9D%BC%EC%9D%84%20%EC%96%B4%EB%94%94%EC%97%90%20%EB%91%90%EB%8A%94%EA%B0%80.md) — FHS 두 축·관리 주체별 설치 경로·`/opt` 번들·OSTree 불변 OS·컨테이너 경계
  - [01-02.systemd 단위 파일은 어디에 있고 어떻게 켜지는가](./01-02.systemd%20%EB%8B%A8%EC%9C%84%20%ED%8C%8C%EC%9D%BC%EC%9D%80%20%EC%96%B4%EB%94%94%EC%97%90%20%EC%9E%88%EA%B3%A0%20%EC%96%B4%EB%96%BB%EA%B2%8C%20%EC%BC%9C%EC%A7%80%EB%8A%94%EA%B0%80.md) — 단위 파일 4경로 우선순위·전체 덮어쓰기 대 drop-in·`.wants/` 링크·부팅 target 순서
  - [01-03.드롭인 설정 계층·사전순 병합](./01-03.%EB%93%9C%EB%A1%AD%EC%9D%B8%20%EC%84%A4%EC%A0%95%20%EA%B3%84%EC%B8%B5%C2%B7%EC%82%AC%EC%A0%84%EC%88%9C%20%EB%B3%91%ED%95%A9.md) — 3계층 동명 마스킹·C 로케일 ASCII 사전순·4가지 병합 의미론·도구별 확장자 필터와 백업 격리
- `02` 네트워크 파일시스템 (`NFS`)
  - [02-01.NFSv4·exports·마운트](./02-01.NFSv4%C2%B7exports%C2%B7%EB%A7%88%EC%9A%B4%ED%8A%B8.md) — NFSv4 단일 포트·`exports` 공백 함정·`root_squash`·`idmap`·`mount.nfs` 위임·`hard`/`ESTALE`/`statfs` 진단
  - [02-02.NFSv4.1 stateid·OPEN-CLOSE 경합](./02-02.NFSv4.1%20stateid%C2%B7OPEN-CLOSE%20%EA%B2%BD%ED%95%A9.md) — `seqid` 경합·`5*HZ` 버그·tracepoint 진단·락 한계
  - 확장 후보: `autofs` · `x-systemd.automount` 지연 마운트와 `SMB/CIFS` 비교
- `03` 로컬 파일시스템·파티셔닝·LVM·ZFS
  - [03-01.로컬 파일시스템·파티셔닝·LVM](./03-01.%EB%A1%9C%EC%BB%AC%20%ED%8C%8C%EC%9D%BC%EC%8B%9C%EC%8A%A4%ED%85%9C%C2%B7%ED%8C%8C%ED%8B%B0%EC%85%94%EB%8B%9D%C2%B7LVM.md) — `ext4`·`XFS`·`btrfs`·`ZFS` 선택 기준, MBR/GPT·`fstab`, LVM 계층 확장·축소 순서와 스냅샷
  - [03-02.ZFS 풀·RAIDZ·스냅샷·암호화](./03-02.ZFS%20%ED%92%80%C2%B7RAIDZ%C2%B7%EC%8A%A4%EB%83%85%EC%83%B7%C2%B7%EC%95%94%ED%98%B8%ED%99%94.md) — vdev·RAIDZ 풀 구성, CoW 스냅샷·롤백 제약, 중복 제거·압축 트레이드오프, 네이티브 암호화·마이그레이션
  - [03-03.inode·예약 블록·ENOSPC 원인 모델](./03-03.inode%C2%B7%EC%98%88%EC%95%BD%20%EB%B8%94%EB%A1%9D%C2%B7ENOSPC%20%EC%9B%90%EC%9D%B8%20%EB%AA%A8%EB%8D%B8.md) — `ENOSPC` 여섯 갈래 커널 경로, `ext4`·`XFS`·`tmpfs` `inode` 상한, `df`/`du` 괴리·예약 블록·`ARG_MAX`·비디스크 한도
  - [03-04.OpenZFS recordsize·압축·Direct IO](./03-04.OpenZFS%20recordsize%C2%B7%EC%95%95%EC%B6%95%C2%B7Direct%20IO.md) — `recordsize`·`LZ4`/`ZSTD`·`O_DIRECT`·다중 vdev 분산
- `04` 블록 계층 암호화 (`dm-crypt`·`LUKS`)
  - [04-01.dm-crypt·LUKS·crypttab](./04-01.dm-crypt%C2%B7LUKS%C2%B7crypttab.md) — `dm-crypt`·`LUKS2` 2계층 구조, `cryptsetup` 볼륨 수명주기, 다중 키 슬롯·헤더 백업, `crypttab` 부팅 복호화
- `05` VFS와 커널 파일시스템 캐시
  - [05-01.VFS 4객체·페이지 캐시·dentry 캐시](./05-01.VFS%204%EA%B0%9D%EC%B2%B4%C2%B7%ED%8E%98%EC%9D%B4%EC%A7%80%20%EC%BA%90%EC%8B%9C%C2%B7dentry%20%EC%BA%90%EC%8B%9C.md) — 4객체 포인터·`dcache`/`icache`·단일 페이지 캐시·블록 RWO 대 NFS RWX
- 후보 — 마운트 통합 체인과 로컬 파일시스템 구현
  - `mount(8) → /sbin/mount.<fstype> · /etc/fstab · .mount 유닛 통합 체인`
  - `inode · 저널링 파일시스템 내부 구조 — ext4(블록 그룹·extent·jbd2 3모드)와 XFS(Allocation Group·B+tree)`
  - `tmpfs 대 ramfs(page cache·swap 연동)` 및 `btrfs(CoW·subvolume·snapshot·체크섬·RAID)`
- 후보 — 쓰기 내구성 경로 (`05-02` 후보: `Page Cache · Writeback · fsync`)
  - `dirty page(vm.dirty_*) → 백그라운드 writeback · 커널 stable page write · 저널 커밋 블로킹 → fsync/fdatasync · O_DIRECT · 디스크 캐시(FUA) 내구성 경계`
- 후보 — 교차 플랫폼 파일시스템 비교
  - `XFS 읽기 속도 비교(WSL2 wsl --mount·VHDX·9P 대 네이티브 리눅스)`
  - `NTFS 파티션(커널 ntfs3 대 FUSE ntfs-3g·MFT·권한)`
  - `Windows NT 커널 파일시스템(I/O 관리자·IRP·필터 드라이버 대 Linux VFS)`



## 상위·이웃·활용처

> 이 폴더와 이어지는 로드맵, 상위 색인, 이웃 정본, 활용처입니다.

- 통합 경로: [OS 학습 로드맵](../../os-keywords.md) — 1단계 Linux 사용과 4단계 디스크·파일시스템 읽기 순서
- 상위: [02_os/ MOC](../../README.md)
- 이웃: [02_os/docs/kernel/](../kernel/README.md) — `OverlayFS`·`mount propagation`·컨테이너 스토리지 커널 정본
- 기초 정본: [LML 05-01 §6 어디에 무엇을 두는가](../../book/learning-modern-linux/05-01.%EB%AA%A8%EB%93%A0%20%EA%B2%83%EC%9D%B4%20%ED%8C%8C%EC%9D%BC%EC%9D%B4%EB%9D%BC%EB%8A%94%20%EB%A7%90%EC%9D%80%20%EC%86%90%EC%9E%A1%EC%9D%B4%EA%B0%80%20%ED%95%98%EB%82%98%EB%9D%BC%EB%8A%94%20%EB%9C%BB%EC%9D%B4%EB%8B%A4.md#6-%EC%96%B4%EB%94%94%EC%97%90-%EB%AC%B4%EC%97%87%EC%9D%84-%EB%91%90%EB%8A%94%EA%B0%80) — FHS 최상위 디렉터리 요약 표와 바인드 마운트 기초
- 활용처: [08_cloud — NFS CSI·PVC 수명·불변성](../../../08_cloud/docs/kubernetes/storage/01-01.NFS%20CSI%C2%B7PVC%20%EC%88%98%EB%AA%85%C2%B7%EB%B6%88%EB%B3%80%EC%84%B1.md) — Kubernetes NFS CSI·PV 반환 정책·`fsGroup` 운영
