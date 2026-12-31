---
title: lvm 참조 시트
tags: [linux, cheatsheet, lvm, lvm2, storage, xfs, ext4, snapshot, cli, reference]
status: draft
source:
  - Ubuntu 26.04 VM 로컬 `man` 원문 — lvm(8), pvcreate(8), vgcreate(8), vgextend(8), lvcreate(8), lvextend(8), lvreduce(8), lvconvert(8), pvs(8), vgs(8), lvs(8), lvremove(8), vgremove(8), pvremove(8), lvmraid(7), vgreduce(8) (lvm2 2.03.31-2ubuntu3)
  - Ubuntu 26.04 VM 로컬 `man` 원문 — mkfs.xfs(8), xfs_growfs(8), xfs(5) (xfsprogs 6.18.0-3), resize2fs(8) (e2fsprogs 1.47.2-3ubuntu4)
  - Linux Kernel Documentation — Device-mapper snapshot support
related:
  - ../README.md
  - ./df·du.md
  - ./dd.md
  - ../../filesystem/03-01.%EB%A1%9C%EC%BB%AC%20%ED%8C%8C%EC%9D%BC%EC%8B%9C%EC%8A%A4%ED%85%9C%C2%B7%ED%8C%8C%ED%8B%B0%EC%85%94%EB%8B%9D%C2%B7LVM.md
  - ../../../book/learning-modern-linux/05-02.%ED%82%A4%EC%9A%B8%20%EB%95%8C%EB%8A%94%20%EC%95%84%EB%9E%98%20%EC%B8%B5%EB%B6%80%ED%84%B0%20%EC%A4%84%EC%9D%BC%20%EB%95%8C%EB%8A%94%20%EC%9C%84%20%EC%B8%B5%EB%B6%80%ED%84%B0.md
updated: "2026-12-31"
---

# lvm 참조 시트

---

> 물리 볼륨(PV)·볼륨 그룹(VG)·논리 볼륨(LV)의 생성, 조회, 무중단 확장, ext4 축소, 스냅샷 구문, 역순 해제를 따라 치며 확인하는 참조 시트입니다.

## 개요

> LVM 명령 묶음은 블록 장치와 파일시스템 사이에 논리 볼륨 계층을 두어 공간을 묶고 늘리거나 줄입니다.

이 시트는 Ubuntu 26.04.1 LTS VM(OrbStack, aarch64)에서 실측했습니다. 커널은 `7.3.7-orbstack` 입니다. 패키지는 `lvm2` 2.03.31-2ubuntu3, `xfsprogs` 6.18.0-3, `e2fsprogs` 1.47.2-3ubuntu4, `util-linux` 2.41.3-3ubuntu2.2 입니다. PV·VG·LV 생성과 확장, ext4 축소, striped 생성, 역순 해제는 직접 실행했습니다.

다만 이 VM 커널은 `dm-snapshot` 타깃을 지원하지 않습니다. 그래서 `lvcreate -s` 실패(`rc=3`)만 실측했습니다. 스냅샷 마운트(`mount -o ro,nouuid`)와 `Data%` 조회, `lvconvert --merge` 는 미실행입니다. 이 셋은 `man` 원문 근거로 적었습니다.[^orb-env] PV·VG·LV 개념과 CoW 내부 구조는 [로컬 파일시스템·파티셔닝·LVM](../../filesystem/03-01.%EB%A1%9C%EC%BB%AC%20%ED%8C%8C%EC%9D%BC%EC%8B%9C%EC%8A%A4%ED%85%9C%C2%B7%ED%8C%8C%ED%8B%B0%EC%85%94%EB%8B%9D%C2%B7LVM.md)에서 다룹니다. CoW 는 Copy-on-Write 로, 변경 시 원본을 덮어쓰기 전에 기존 블록을 스냅샷 영역에 복사해 두는 방식입니다.



## 핵심 문법

> LVM 명령은 보통 대상 계층(PV·VG·LV)으로 명령 접두사를 고르고, 크기(`-L`)와 이름(`-n`) 같은 옵션으로 동작을 정합니다.

```bash
# 호출 형태 (주요 명령 SYNOPSIS 요약)
pvcreate 장치...
vgcreate VG PV...
lvcreate -L 크기 -n LV VG
lvcreate --type striped -i N -I KiB -L 크기 -n LV VG
pvs | vgs | lvs
vgextend VG PV...
lvextend [-r] -L +크기 /dev/VG/LV
xfs_growfs 마운트_경로
resize2fs /dev/VG/LV
lvreduce [-r] -L 크기 /dev/VG/LV
lvcreate -s -L 크기 -n SNAP /dev/VG/LV
lvconvert --merge /dev/VG/SNAP
lvremove /dev/VG/LV && vgremove VG && pvremove PV...

# PV·VG·LV 를 만들고 요약 상태를 확인한다 (PV·VG·LV 생성과 계층 조회)
sudo pvcreate "$PV1"
sudo vgcreate vg_cmdlab "$PV1"
sudo lvcreate -L 96M -n lv_ext4 vg_cmdlab
sudo pvs && sudo vgs && sudo lvs

# 새 PV 를 더하고 ext4·XFS 를 온라인 확장한다 (무중단 온라인 확장)
sudo vgextend vg_cmdlab "$PV2"
sudo lvextend -r -L +64M /dev/vg_cmdlab/lv_ext4
sudo lvextend -L +64M /dev/vg_cmdlab/lv_xfs
sudo xfs_growfs /tmp/cmdlab-lvm/mnt-xfs

# 언마운트한 ext4 를 점검 뒤 축소한다 (ext4 오프라인 축소)
sudo e2fsck -f -p /dev/vg_cmdlab/lv_ext4
sudo lvreduce -y -r -L 96M /dev/vg_cmdlab/lv_ext4

# CoW 스냅샷을 만들고 원본으로 병합한다 — dm-snapshot 미지원으로 미실행 (CoW 스냅샷 생성·마운트·병합)
sudo lvcreate -s -L 32M -n snap_xfs /dev/vg_cmdlab/lv_xfs
sudo mount -o ro,nouuid /dev/vg_cmdlab/snap_xfs /tmp/cmdlab-lvm/mnt-snap
sudo lvconvert --merge /dev/vg_cmdlab/snap_xfs

# 마운트·LV·VG·PV 순으로 거슬러 지운다 (역순 구성 해제와 실습 정리)
sudo lvremove -y /dev/vg_cmdlab/lv_ext4 /dev/vg_cmdlab/lv_xfs
sudo vgremove -y vg_cmdlab
sudo pvremove -y "$PV1" "$PV2"
```

### lvs 기본 출력 열

> `lvs` 가 기본으로 찍는 열 가운데 이 시트에서 읽는 필드입니다.[^lvs-man]

```bash
# 열      뜻
# LV      논리 볼륨 이름
# VG      소속 볼륨 그룹 이름
# Attr    상태 문자 열. 5번째 자리가 활성(a) 또는 무효 스냅샷(I)을 뜻한다
# LSize   논리 볼륨 크기
# Origin  스냅샷이 바라보는 원본 LV 이름
# Data%   스냅샷·씬 풀의 데이터 영역 사용률(%)
```



## 종료 코드

> LVM 도구는 성공하면 0, 실패하면 0 이 아닌 코드를 돌려주며 릴리스마다 세부 코드가 바뀔 수 있습니다.[^lvm-exit]

```bash
# 0  성공
# 3  옵션·인자 해석 오류 또는 필수 커널 타깃 미감지(이 VM 실측)
# 5  없는 VG·LV 조회, 축소 불가 파일시스템 등 실행 실패(이 VM 실측)

# 모르는 옵션
sudo lvs --badopt; echo $?

# 없는 LV 조회 (vg_cmdlab 생성 전 실행 기준)
sudo lvs /dev/vg_cmdlab/no_such_lv; echo $?

# 없는 VG 제거
sudo vgremove no_such_vg; echo $?
```

```bash
# 결과
lvs: unrecognized option '--badopt'
  Error during parsing of command line.
3
  Volume group "vg_cmdlab" not found
  Cannot process volume group vg_cmdlab
5
  Volume group "no_such_vg" not found
  Cannot process volume group no_such_vg
5
```

`lvm(8)` 은 세부 실패 코드가 판올림에 따라 달라질 수 있다고 적습니다.[^lvm-exit] 스크립트에서는 특정 숫자 대신 `0` 과 비영(`!= 0`)으로 성패를 가릅니다.



## 유스케이스

> 실제 디스크(`/dev/vd*`, `/dev/sd*`)와 시스템 기존 VG 는 건드리지 않고 루프백 이미지와 전용 `vg_cmdlab`·`vg_strlab` 만 씁니다.

### 실습 준비

> 아래 블록은 전용 폴더 `/tmp/cmdlab-lvm/` 에 루프백 이미지 2개와 마운트 지점을 만들고 루프 장치 경로를 변수에 담습니다.

필요 패키지는 `lvm2`, `xfsprogs`, `e2fsprogs`, `util-linux` 입니다. `xfsprogs 6.18.0-3` 은 300MB 미만 XFS 생성을 거절하므로 `pv1.img` 를 `512M` 로 잡습니다.

```bash
# 미설치 시: sudo apt-get -o DPkg::Lock::Timeout=120 install -y lvm2 xfsprogs e2fsprogs

# 「PV·VG·LV 생성과 계층 조회」 부터 여러 곳이 쓰는 마운트 폴더와 이미지
mkdir -p /tmp/cmdlab-lvm/mnt-ext4 /tmp/cmdlab-lvm/mnt-xfs

# pv1.img 512M(ext4+XFS용), pv2.img 256M(확장용) 희소 이미지를 만든다
truncate -s 512M /tmp/cmdlab-lvm/pv1.img
truncate -s 256M /tmp/cmdlab-lvm/pv2.img

# 희소 이미지를 빈 루프 장치에 연결하고 경로를 PV1·PV2 에 저장한다
#   losetup --find --show   비어 있는 /dev/loopN 을 골라 연결하고 경로를 찍는다
PV1=$(sudo losetup --find --show /tmp/cmdlab-lvm/pv1.img)
PV2=$(sudo losetup --find --show /tmp/cmdlab-lvm/pv2.img)
echo "$PV1 $PV2"
```

```bash
# 결과 (환경마다 loop 번호가 다를 수 있음)
/dev/loop0 /dev/loop1
```

### PV·VG·LV 생성과 계층 조회

> 루프 장치 하나를 PV 로 초기화하고 VG(`vg_cmdlab`)를 만든 뒤 ext4·XFS 용 LV 를 잘라 마운트합니다.

```bash
# PV 를 만들고 VG 에 담은 뒤 LV 두 개를 만든다
#   pvcreate 장치      장치에 LVM 라벨과 메타데이터 영역을 기록한다
#   vgcreate VG PV     PV 를 묶어 볼륨 그룹을 만든다
#   lvcreate -L 크기   만들 LV 용량을 지정한다
#   lvcreate -n 이름   만들 LV 이름을 지정한다
sudo pvcreate "$PV1"
sudo vgcreate vg_cmdlab "$PV1"
sudo lvcreate -L 96M -n lv_ext4 vg_cmdlab
sudo lvcreate -L 320M -n lv_xfs vg_cmdlab
```

```bash
# 결과
  Physical volume "/dev/loop0" successfully created.
  Volume group "vg_cmdlab" successfully created
  Logical volume "lv_ext4" created.
  Logical volume "lv_xfs" created.
```

```bash
# 세 계층 요약과 /dev 심볼릭 링크 경로를 확인한다
sudo pvs
sudo vgs
sudo lvs
ls -l /dev/vg_cmdlab/lv_ext4 /dev/mapper/vg_cmdlab-lv_ext4
```

```bash
# 결과 (타임스탬프와 loop/dm 번호는 환경마다 다름)
  PV         VG        Fmt  Attr PSize   PFree 
  /dev/loop0 vg_cmdlab lvm2 a--  508.00m 92.00m
  VG        #PV #LV #SN Attr   VSize   VFree 
  vg_cmdlab   1   2   0 wz--n- 508.00m 92.00m
  LV      VG        Attr       LSize   Pool Origin Data%  Meta%  Move Log Cpy%Sync Convert
  lv_ext4 vg_cmdlab -wi-a-----  96.00m                                                    
  lv_xfs  vg_cmdlab -wi-a----- 320.00m                                                    
lrwxrwxrwx 1 root root 7 Dec 30 13:55 /dev/mapper/vg_cmdlab-lv_ext4 -> ../dm-0
lrwxrwxrwx 1 root root 7 Dec 30 13:55 /dev/vg_cmdlab/lv_ext4 -> ../dm-0
```

`512M` 이미지의 `PSize` 는 `508.00m` 입니다. `pvs -o pe_start,pv_pe_count` 기준 메타데이터 1MiB 를 뺀 뒤 4MiB 단위에 못 미치는 3MiB 가 남기 때문입니다. 127 PE(508MiB)가 배정되며, extent(PE/LE)는 LVM 이 디스크 용량을 나누어 배분하는 기본 블록 단위입니다. `lvm(8)` 은 `/dev/mapper` 가 내부용이라 스크립트에서는 `/dev/<vg>/<lv>` 를 쓰라고 권합니다.[^lvm-devpath]

```bash
# 각 LV 를 ext4·XFS 로 포맷하고 마운트한 뒤 확인용 파일을 쓴다
#   mkfs.ext4 -q   ext4 생성 진행 출력을 줄인다
#   mkfs.xfs -q    XFS 생성 출력을 줄인다
sudo mkfs.ext4 -q /dev/vg_cmdlab/lv_ext4
sudo mkfs.xfs -q /dev/vg_cmdlab/lv_xfs
sudo mount /dev/vg_cmdlab/lv_ext4 /tmp/cmdlab-lvm/mnt-ext4
sudo mount /dev/vg_cmdlab/lv_xfs /tmp/cmdlab-lvm/mnt-xfs
echo "sample-ext4" | sudo tee /tmp/cmdlab-lvm/mnt-ext4/hello.txt >/dev/null
echo "sample-xfs" | sudo tee /tmp/cmdlab-lvm/mnt-xfs/hello.txt >/dev/null
df -hT /tmp/cmdlab-lvm/mnt-ext4 /tmp/cmdlab-lvm/mnt-xfs
```

```bash
# 결과
Filesystem                    Type  Size  Used Avail Use% Mounted on
/dev/mapper/vg_cmdlab-lv_ext4 ext4   86M  156K   80M   1% /tmp/cmdlab-lvm/mnt-ext4
/dev/mapper/vg_cmdlab-lv_xfs  xfs   256M   22M  235M   9% /tmp/cmdlab-lvm/mnt-xfs
```

`lv_xfs` 크기는 320MiB 인데 `df -hT` 의 `Size` 는 `256M` 입니다. 내부 저널 로그 64MiB(4KiB 블록 16384개)가 빠졌기 때문입니다.

### 무중단 온라인 확장

> 두 번째 PV 를 VG 에 더한 뒤 마운트를 풀지 않고 ext4 는 `-r` 한 줄로, XFS 는 `lvextend` 와 `xfs_growfs` 두 단계로 키웁니다.

```bash
# 두 번째 루프 장치를 PV 로 만들어 vg_cmdlab 에 편입한다
#   vgextend VG PV   기존 VG 에 새 PV 공간을 더한다
sudo pvcreate "$PV2"
sudo vgextend vg_cmdlab "$PV2"

# ext4 는 -r 로 LV 와 파일시스템을 한 번에 확장한다
#   lvextend -r   LV 크기 변경 뒤 파일시스템 확장 도구를 함께 부른다 (--resizefs)
#   lvextend -L   +접두사를 주면 현재 크기에서 지정한 만큼 늘린다
sudo lvextend -r -L +64M /dev/vg_cmdlab/lv_ext4
```

```bash
# 결과
  Physical volume "/dev/loop1" successfully created.
  Volume group "vg_cmdlab" successfully extended
  File system ext4 found on vg_cmdlab/lv_ext4 mounted at /tmp/cmdlab-lvm/mnt-ext4.
  Size of logical volume vg_cmdlab/lv_ext4 changed from 96.00 MiB (24 extents) to 160.00 MiB (40 extents).
  Extending file system ext4 to 160.00 MiB (167772160 bytes) on vg_cmdlab/lv_ext4...
resize2fs /dev/vg_cmdlab/lv_ext4
resize2fs 1.47.2 (1-Jan-2025)
Filesystem at /dev/vg_cmdlab/lv_ext4 is mounted on /tmp/cmdlab-lvm/mnt-ext4; on-line resizing required
old_desc_blocks = 1, new_desc_blocks = 1
The filesystem on /dev/vg_cmdlab/lv_ext4 is now 40960 (4k) blocks long.

resize2fs done
  Extended file system ext4 on vg_cmdlab/lv_ext4.
  Logical volume vg_cmdlab/lv_ext4 successfully resized.
```

```bash
# XFS 는 LV 를 먼저 늘린 뒤 마운트된 경로에 xfs_growfs 를 실행한다
#   xfs_growfs 경로   마운트된 XFS 데이터 섹션을 온라인 확장한다
sudo lvextend -L +64M /dev/vg_cmdlab/lv_xfs
sudo xfs_growfs /tmp/cmdlab-lvm/mnt-xfs
df -hT /tmp/cmdlab-lvm/mnt-ext4 /tmp/cmdlab-lvm/mnt-xfs
```

```bash
# 결과
  Size of logical volume vg_cmdlab/lv_xfs changed from 320.00 MiB (80 extents) to 384.00 MiB (96 extents).
  Logical volume vg_cmdlab/lv_xfs successfully resized.
meta-data=/dev/mapper/vg_cmdlab-lv_xfs isize=512    agcount=4, agsize=20480 blks
         =                       sectsz=512   attr=2, projid32bit=1
         =                       crc=1        finobt=1, sparse=1, rmapbt=1
         =                       reflink=1    bigtime=1 inobtcount=1 nrext64=1
         =                       exchange=0   metadir=0
data     =                       bsize=4096   blocks=81920, imaxpct=25
         =                       sunit=0      swidth=0 blks
naming   =version 2              bsize=4096   ascii-ci=0, ftype=1, parent=0
log      =internal log           bsize=4096   blocks=16384, version=2
         =                       sectsz=512   sunit=0 blks, lazy-count=1
realtime =none                   extsz=4096   blocks=0, rtextents=0
         =                       rgcount=0    rgsize=0 extents
         =                       zoned=0      start=0 reserved=0
data blocks changed from 81920 to 98304
Filesystem                    Type  Size  Used Avail Use% Mounted on
/dev/mapper/vg_cmdlab-lv_ext4 ext4  144M  156K  137M   1% /tmp/cmdlab-lvm/mnt-ext4
/dev/mapper/vg_cmdlab-lv_xfs  xfs   320M   23M  298M   8% /tmp/cmdlab-lvm/mnt-xfs
```

`data blocks changed from 81920 to 98304` 줄로 64MiB(16384블록) 증가를 확인합니다. `df -hT` 도 ext4 는 `86M` 에서 `144M` 로, XFS 는 `256M` 에서 `320M` 로 늘었습니다. `xfs_growfs(8)` 는 마운트된 상태만 허용하며 인자로 마운트 포인트 또는 마운트된 블록 장치를 받습니다.[^xfs-growfs-man]

### ext4 오프라인 축소

> ext4 는 언마운트와 강제 점검 뒤 `lvreduce -r` 로 파일시스템을 먼저 줄이고 하위 LV 를 줄입니다.

```bash
# 언마운트한 뒤 e2fsck 로 점검하고 -r 로 파일시스템·LV 를 함께 줄인다
#   e2fsck -f     깨끗한 상태여도 강제로 전체 점검한다
#   e2fsck -p     안전한 항목만 대화 없이 자동 수리한다
#   lvreduce -y   확인 프롬프트에 자동으로 yes 를 답한다
#   lvreduce -r   LV 축소 전 fsck 와 파일시스템 축소를 먼저 수행한다
sudo umount /tmp/cmdlab-lvm/mnt-ext4
sudo e2fsck -f -p /dev/vg_cmdlab/lv_ext4
sudo lvreduce -y -r -L 96M /dev/vg_cmdlab/lv_ext4
sudo mount /dev/vg_cmdlab/lv_ext4 /tmp/cmdlab-lvm/mnt-ext4
cat /tmp/cmdlab-lvm/mnt-ext4/hello.txt
df -h /tmp/cmdlab-lvm/mnt-ext4
```

```bash
# 결과
/dev/vg_cmdlab/lv_ext4: 13/49152 files (7.7% non-contiguous), 4165/40960 blocks
  File system ext4 found on vg_cmdlab/lv_ext4.
  File system size (160.00 MiB) is larger than the requested size (96.00 MiB).
  File system reduce is required using resize2fs.
  File system fsck will be run before reduce.
  Reducing file system ext4 to 96.00 MiB (100663296 bytes) on vg_cmdlab/lv_ext4...
e2fsck /dev/vg_cmdlab/lv_ext4
/dev/vg_cmdlab/lv_ext4: 13/49152 files (7.7% non-contiguous), 4165/40960 blocks
e2fsck done
resize2fs /dev/vg_cmdlab/lv_ext4 98304k
resize2fs 1.47.2 (1-Jan-2025)
Resizing the filesystem on /dev/vg_cmdlab/lv_ext4 to 24576 (4k) blocks.
The filesystem on /dev/vg_cmdlab/lv_ext4 is now 24576 (4k) blocks long.

resize2fs done
  Reduced file system ext4 on vg_cmdlab/lv_ext4.
  Size of logical volume vg_cmdlab/lv_ext4 changed from 160.00 MiB (40 extents) to 96.00 MiB (24 extents).
  Logical volume vg_cmdlab/lv_ext4 successfully resized.
sample-ext4
Filesystem                     Size  Used Avail Use% Mounted on
/dev/mapper/vg_cmdlab-lv_ext4   86M  156K   81M   1% /tmp/cmdlab-lvm/mnt-ext4
```

출력 순서에서 `resize2fs` 가 LV 축소(`160.00 MiB` → `96.00 MiB`)보다 먼저 돕니다. 재마운트 뒤 `sample-ext4` 내용과 `86M` 크기가 유지됩니다.

### CoW 스냅샷 생성·마운트·병합

> `modprobe dm-snapshot` 으로 모듈을 시도한 뒤 `dmsetup targets` 로 지금 로드된 타깃을 확인하며, 이 VM 은 미지원이라 생성 실패(`rc=3`)만 실측합니다.

```bash
# 모듈을 먼저 불러와 보고, 지금 커널에 로드된 device-mapper 타깃을 확인한다
sudo modprobe dm-snapshot; echo "rc=$?"
sudo dmsetup targets
```

```bash
# 결과
modprobe: FATAL: Module dm-snapshot not found in directory /lib/modules/7.3.7-orbstack
rc=1
striped          v1.7.0
linear           v1.5.0
error            v1.7.0
```

`dmsetup targets` 는 지금 커널에 로드된(`currently-loaded`) 타깃만 보여 줍니다.[^orb-env] 지원 여부를 확인하려면 먼저 `modprobe dm-snapshot` 을 시도합니다. 이 VM 은 모듈이 없어 실패하고 `snapshot`·`snapshot-origin`·`snapshot-merge` 타깃이 보이지 않습니다. 그대로 `lvcreate -s` 를 실행하면 커널 모듈 부재로 실패합니다.

```bash
# XFS 스냅샷 생성 시도 — 이 VM 커널에서는 exit 3 으로 실패한다
#   lvcreate -s   원본 LV 의 CoW 스냅샷 볼륨을 만든다 (--snapshot)
sudo lvcreate -s -L 32M -n snap_xfs /dev/vg_cmdlab/lv_xfs; echo $?
```

```bash
# 결과
modprobe: FATAL: Module dm-snapshot not found in directory /lib/modules/7.3.7-orbstack
  /sbin/modprobe failed: 1
  snapshot: Required device-mapper target(s) not detected in your kernel.
  Run `lvcreate --help' for more information.
3
```

`dm-snapshot` 지원 일반 리눅스 커널에서는 아래 순서로 스냅샷 생성, XFS 중복 UUID 우회 마운트, 사용률 조회, 병합 복원을 진행합니다. 이 VM 에서는 미실행이며 `man` 원문 근거 구문만 싣습니다.[^snap-man][^xfs-nouuid][^merge-man]

```bash
# 구문 참고 (미실행 · dm-snapshot 지원 커널 필요)
#   mount -o ro,nouuid   원본 XFS 와 같은 UUID 를 허용해 읽기 전용으로 붙인다
#   lvs -o 목록          출력할 열을 쉼표로 고른다
#   lvconvert --merge    CoW 스냅샷을 원본 LV 에 병합하고 스냅샷을 지운다
sudo lvcreate -s -L 32M -n snap_xfs /dev/vg_cmdlab/lv_xfs
sudo mkdir -p /tmp/cmdlab-lvm/mnt-snap
sudo mount -o ro,nouuid /dev/vg_cmdlab/snap_xfs /tmp/cmdlab-lvm/mnt-snap
sudo lvs -o lv_name,lv_attr,data_percent vg_cmdlab
sudo umount /tmp/cmdlab-lvm/mnt-snap
sudo umount /tmp/cmdlab-lvm/mnt-xfs
sudo lvconvert --merge /dev/vg_cmdlab/snap_xfs
sudo mount /dev/vg_cmdlab/lv_xfs /tmp/cmdlab-lvm/mnt-xfs
```

### 역순 구성 해제와 실습 정리

> 마운트부터 LV·VG·PV·루프 장치·임시 폴더까지 만든 순서의 정반대로 지웁니다.

```bash
# 마운트를 풀고 LV -> VG -> PV -> 루프 장치 -> 임시 폴더 순으로 정리한다
#   lvremove -y   활성 LV 해제 확인 프롬프트를 건너뛴다
#   vgremove -y   VG 제거 확인 프롬프트를 건너뛴다
#   pvremove -y   장치에서 LVM 라벨을 지운다
#   losetup -d    루프 장치 연결을 해제한다
sudo umount /tmp/cmdlab-lvm/mnt-ext4 /tmp/cmdlab-lvm/mnt-xfs
sudo lvremove -y /dev/vg_cmdlab/lv_ext4 /dev/vg_cmdlab/lv_xfs
sudo vgremove -y vg_cmdlab
sudo pvremove -y "$PV1" "$PV2"
sudo losetup -d "$PV1" "$PV2"
rm -rf /tmp/cmdlab-lvm
```

```bash
# 결과
  Logical volume "lv_ext4" successfully removed.
  Logical volume "lv_xfs" successfully removed.
  Volume group "vg_cmdlab" successfully removed
  Labels on physical volume "/dev/loop0" successfully wiped.
  Labels on physical volume "/dev/loop1" successfully wiped.
```

실제 서버의 영구 마운트 볼륨이라면 `lvremove` 전에 `/etc/fstab` 항목도 함께 지워 부팅 실패를 막습니다.

### striped LV 생성 (-i · -I)

> 기본 `linear` 와 달리 여러 PV 에 블록을 병렬 분산하려면 `-i`(필요하면 `-I`)를 지정해 `striped` LV 를 만듭니다.

`lvcreate` 에서 `--type` 과 `-i` 를 모두 생략하면 `linear` 가 됩니다. 반대로 `-i 2` 이상을 주면 `--type striped` 를 생략해도 `striped` 세그먼트가 생성됩니다.[^striped-man]

`linear` 는 첫 PV 부터 차례로 채웁니다. 그래서 LV 가 첫 PV 안에 머무는 동안만 그 PV 의 성능 한도에 묶입니다. 병렬 분산이 필요하면 RAID0 상당 구성인 `striped` 를 씁니다. RAID0 은 패리티 없이 여러 디스크에 데이터를 번갈아 기록하는 방식입니다. 커널이 `striped` 타깃을 지원해야 합니다.

- 실행 전 확인: `sudo vgs vg_strlab` 이 이미 조회되면 실행하지 마십시오(끝의 정리 명령이 해당 VG 의 LV 를 모두 삭제합니다).
- 무이중화 위험: 패리티가 없어 구성 PV 1개만 잃어도 `striped` LV 전체가 유실됩니다.[^lvmraid-man]
- 포맷 주의: `mkfs.xfs -f` 는 기존 데이터를 지우므로 빈 실습 LV 에서만 실행합니다.

```bash
# 독립 임시 VG 로 linear 대 striped 생성·XFS 자동 정렬·불균형 확장 실패를 재현한다
mkdir -p /tmp/cmdlab-lvm-stripe
truncate -s 700M /tmp/cmdlab-lvm-stripe/pv1.img
truncate -s 700M /tmp/cmdlab-lvm-stripe/pv2.img
SPV1=$(sudo losetup --find --show /tmp/cmdlab-lvm-stripe/pv1.img)
SPV2=$(sudo losetup --find --show /tmp/cmdlab-lvm-stripe/pv2.img)
sudo pvcreate -q "$SPV1" "$SPV2"
sudo vgcreate -q vg_strlab "$SPV1" "$SPV2"

# 기본 linear LV(128MiB)와 2-PV striped LV(1GiB)를 같은 VG 에 만든다
#   --type striped   여러 PV 에 블록을 번갈아 분산한다 (-i 2 이상이면 생략 가능)
#   -i N             스트라이프에 참여할 PV 개수(stripes)를 정한다
#   -I KiB           한 PV 에 연속 기록할 청크 크기다 (기본 64KiB, 2의 거듭제곱, PE 이하)
sudo lvcreate -L 128M -n lv_lin vg_strlab
sudo lvcreate \
  --type striped \
  -i 2 \
  -I 64 \
  -L 1G \
  -n lv_stripe \
  vg_strlab

# Type(세그먼트 유형)·#Str(참여 PV 수)·Stripe(청크 크기)·Devices(PV 내 시작 PE 번호) 조회
sudo lvs -o lv_name,vg_name,segtype,stripes,stripe_size,devices vg_strlab

# 1GiB striped LV 에서 mkfs.xfs 자동 정렬 확인 (-f 는 빈 실습 LV 에서만 실행)
sudo mkfs.xfs -f /dev/vg_strlab/lv_stripe

# PV 별 여유를 확인하고 총여유(240MiB) 이내인 +128M 확장을 시도한다
sudo pvs -o pv_name,pv_size,pv_free
sudo lvextend -L +128M /dev/vg_strlab/lv_stripe; echo "rc=$?"

# 2의 거듭제곱이 아닌 크기(-I 48)와 PE(4MiB) 초과 크기(-I 8192)를 대조한다
sudo lvcreate \
  --type striped \
  -i 2 \
  -I 48 \
  -L 16M \
  -n lv_bad1 \
  vg_strlab; echo "rc=$?"
sudo lvcreate \
  --type striped \
  -i 2 \
  -I 8192 \
  -L 16M \
  -n lv_bad2 \
  vg_strlab; echo "rc=$?"

# 임시 LV·VG·PV·루프 장치·폴더를 역순으로 지운다
sudo lvremove -q -y vg_strlab
sudo vgremove -q -y vg_strlab
sudo pvremove -q -y "$SPV1" "$SPV2"
sudo losetup -d "$SPV1" "$SPV2"
rm -rf /tmp/cmdlab-lvm-stripe
```

```bash
# 결과
  Physical volume "/dev/loop0" successfully created.
  Physical volume "/dev/loop1" successfully created.
  Volume group "vg_strlab" successfully created
  Logical volume "lv_lin" created.
  Logical volume "lv_stripe" created.
  LV        VG        Type    #Str Stripe Devices                     
  lv_lin    vg_strlab linear     1     0  /dev/loop0(0)               
  lv_stripe vg_strlab striped    2 64.00k /dev/loop0(32),/dev/loop1(0)
meta-data=/dev/vg_strlab/lv_stripe isize=512    agcount=8, agsize=32752 blks
         =                       sectsz=512   attr=2, projid32bit=1
         =                       crc=1        finobt=1, sparse=1, rmapbt=1
         =                       reflink=1    bigtime=1 inobtcount=1 nrext64=1
         =                       exchange=0   metadir=0
data     =                       bsize=4096   blocks=262016, imaxpct=25
         =                       sunit=16     swidth=32 blks
naming   =version 2              bsize=4096   ascii-ci=0, ftype=1, parent=0
log      =internal log           bsize=4096   blocks=16384, version=2
         =                       sectsz=512   sunit=16 blks, lazy-count=1
realtime =none                   extsz=4096   blocks=0, rtextents=0
         =                       rgcount=0    rgsize=0 extents
         =                       zoned=0      start=0 reserved=0
Discarding blocks...Done.
  PV         PSize   PFree  
  /dev/loop0 696.00m  56.00m
  /dev/loop1 696.00m 184.00m
  Using stripesize of last segment 64.00 KiB
  Insufficient suitable allocatable extents for logical volume lv_stripe: 4 more required
rc=5
  Invalid stripe size 48.00 KiB.
  Run `lvcreate --help' for more information.
rc=3
  Reducing requested stripe size 8.00 MiB to maximum, physical extent size 4.00 MiB.
  Logical volume "lv_bad2" created.
rc=0
  Logical volume "lv_lin" successfully removed.
  Logical volume "lv_stripe" successfully removed.
  Logical volume "lv_bad2" successfully removed.
  Volume group "vg_strlab" successfully removed
  Labels on physical volume "/dev/loop0" successfully wiped.
  Labels on physical volume "/dev/loop1" successfully wiped.
```

`lvs` 출력에서 `Type` 은 세그먼트 유형, `#Str` 은 참여 PV 수, `Stripe` 은 PV 당 연속 기록 청크 크기입니다. `Devices` 뒤 괄호 숫자는 해당 PV 안의 시작 PE 번호입니다.[^lvs-fields] `lv_lin` 이 `128 MiB`(32PE)를 먼저 써서 `lv_stripe` 는 `/dev/loop0(32)` 부터 시작합니다.

별도 실행 확인에서 `-I` 를 생략하면 `Using default stripesize 64.00 KiB.` 와 함께 `64.00k` 가 적용됐습니다. 스트라이프 크기가 PE(`4.00 MiB`)를 넘으면 오류 대신 PE 크기로 자동 축소됩니다.

운영 전 확인 사항:

- 확장 여유 PV 균형: 기본 `normal` 할당 정책은 병렬 스트라이프를 같은 PV 에 두지 않습니다.[^alloc-man] 기존 폭(`-i N`)을 이어받아 `lvextend` 하려면 `N`개 PV 모두에 여유 PE 가 있어야 합니다. 예를 들어 `-i 2` 로 `+128M` 를 늘리려면 PV 당 `64 MiB`(16PE)가 필요합니다. 위 실측은 총여유가 `240.00m` 이지만 `loop0` 에 `56.00m` 만 남아 실패(`rc=5`)했습니다. 부족하면 `N`개 단위로 `vgextend` 합니다.
- `linear` 장애 범위: 여러 PV 에 걸친 `linear` 는 한 PV 가 손상되면 그 PV 에 매핑된 익스텐트만 잃습니다. 다만 파일시스템 메타데이터나 슈퍼블록이 거기 있으면 마운트에 실패합니다. `partial` 활성화로 남은 PV 데이터를 살릴 여지가 있습니다. 하지만 `vgreduce --removemissing --force` 는 부분 LV 전체를 지웁니다.[^linear-loss]
- `striped` 장애 범위: 패리티가 없어 구성 PV 1개만 손상돼도 LV 전체 오프셋이 깨져 파일시스템 전체가 유실됩니다.[^lvmraid-man] 무이중화 VG 에서는 `linear` 와 `striped` 모두 상위 복제나 정기 백업이 필요합니다.
- XFS 자동 정렬: `mkfs.xfs(8)` 는 기준을 `larger than 1GB` 로 적습니다. 실제 `xfsprogs 6.18.0` 소스는 `1 GiB` 미만이면 자동 적용을 건너뜁니다.[^xfs-stripe-man] `384MiB` 별도 실행 확인에서도 `small data volume` 메시지와 함께 `sunit=0 swidth=0 blks` 로 포맷됐습니다.
- XFS 정렬 수동 지정: `su`(바이트)와 `sunit`(512B 섹터)은 PV 당 연속 기록 단위입니다. `sw` 는 참여 PV 수(배수)이고 `swidth` 는 단위 × `sw` 의 전체 폭(512B 섹터)입니다. 위 `64 KiB` 단위·`128 KiB` 폭(`sw=2`)은 4KiB 블록 기준 출력 `sunit=16 / swidth=32` 입니다. 512B 섹터 기준 옵션으로는 `sunit=128 / swidth=256` 과 같습니다. `-d su=64k,sw=2` 와 `-d sunit=128,swidth=256` 은 포맷 시점 옵션입니다. `-d noalign` 이나 자동 감지 누락 때만 쓰며 데이터가 있는 LV 에 `mkfs.xfs -f` 를 다시 치면 기존 데이터가 사라집니다.



## 주의사항과 동작 원리

### lvextend 뒤 df 크기가 그대로인 이유

> `-r` 없이 `lvextend` 만 치면 블록 장치 크기만 늘어나므로 `resize2fs` 나 `xfs_growfs` 로 파일시스템을 따로 키워야 합니다.

`lvextend(8)` 는 `-r`(`--resizefs`) 을 줄 때만 파일시스템 크기 변경 명령을 함께 부릅니다.[^lvextend-man] 아래 블록은 「실습 정리」 뒤에도 단독 실행됩니다.

```bash
# 독립 임시 VG 로 -r 누락 시 df 변화 없음과 resize2fs 뒤 증가를 재현한다
mkdir -p /tmp/cmdlab-lvm-note/mnt
truncate -s 192M /tmp/cmdlab-lvm-note/pv.img
NPV=$(sudo losetup --find --show /tmp/cmdlab-lvm-note/pv.img)
sudo pvcreate -q "$NPV"
sudo vgcreate -q vg_cmdlab "$NPV"
sudo lvcreate -q -L 96M -n lv_demo vg_cmdlab
sudo mkfs.ext4 -q /dev/vg_cmdlab/lv_demo
sudo mount /dev/vg_cmdlab/lv_demo /tmp/cmdlab-lvm-note/mnt
df -h /tmp/cmdlab-lvm-note/mnt | tail -n 1

# -r 없이 LV 만 32MiB 늘려도 df 는 86M 그대로다
sudo lvextend -L +32M /dev/vg_cmdlab/lv_demo
df -h /tmp/cmdlab-lvm-note/mnt | tail -n 1

# resize2fs 를 따로 실행해야 파일시스템이 118M 로 늘어난다
sudo resize2fs /dev/vg_cmdlab/lv_demo
df -h /tmp/cmdlab-lvm-note/mnt | tail -n 1

sudo umount /tmp/cmdlab-lvm-note/mnt
sudo lvremove -q -y /dev/vg_cmdlab/lv_demo
sudo vgremove -q -y vg_cmdlab
sudo pvremove -q -y "$NPV"
sudo losetup -d "$NPV"
rm -rf /tmp/cmdlab-lvm-note
```

```bash
# 결과
  Physical volume "/dev/loop0" successfully created.
  Volume group "vg_cmdlab" successfully created
  Logical volume "lv_demo" created.
/dev/mapper/vg_cmdlab-lv_demo   86M  152K   80M   1% /tmp/cmdlab-lvm-note/mnt
  Size of logical volume vg_cmdlab/lv_demo changed from 96.00 MiB (24 extents) to 128.00 MiB (32 extents).
  Logical volume vg_cmdlab/lv_demo successfully resized.
/dev/mapper/vg_cmdlab-lv_demo   86M  152K   80M   1% /tmp/cmdlab-lvm-note/mnt
resize2fs 1.47.2 (1-Jan-2025)
Filesystem at /dev/vg_cmdlab/lv_demo is mounted on /tmp/cmdlab-lvm-note/mnt; on-line resizing required
old_desc_blocks = 1, new_desc_blocks = 1
The filesystem on /dev/vg_cmdlab/lv_demo is now 32768 (4k) blocks long.

/dev/mapper/vg_cmdlab-lv_demo  118M  152K  112M   1% /tmp/cmdlab-lvm-note/mnt
  Logical volume "lv_demo" successfully removed.
  Volume group "vg_cmdlab" successfully removed
  Labels on physical volume "/dev/loop0" successfully wiped.
```

### ext4 축소 순서와 XFS 축소 한계

> 파일시스템보다 하위 LV 를 먼저 줄이면 뒷부분 데이터가 잘리고, `lvreduce -r` 은 XFS 축소를 거절합니다.

`resize2fs(8)` 는 파티션·LV 를 줄이기 전에 파일시스템을 먼저 줄이라고 못박습니다.[^resize2fs-man] `lvreduce(8)` 는 `--fs ignore` 가 파일시스템을 파괴할 수 있다고 경고합니다. `-r` 축소 시 XFS 를 거절합니다.[^lvreduce-man] 운영 용량을 회수하는 일반 XFS 축소는 사실상 불가능합니다. 커널·`xfs_growfs -D` 의 마지막 AG(Allocation Group) 빈 꼬리를 줄이는 제한 기능만 있습니다.[^xfs-growfs-man] 아래 블록도 단독 실행됩니다.

```bash
# 독립 XFS 볼륨에 lvreduce -r 을 시도해 거절(rc=5)을 확인한다
mkdir -p /tmp/cmdlab-lvm-note/mnt
truncate -s 384M /tmp/cmdlab-lvm-note/pv.img
NPV=$(sudo losetup --find --show /tmp/cmdlab-lvm-note/pv.img)
sudo pvcreate -q "$NPV"
sudo vgcreate -q vg_cmdlab "$NPV"
sudo lvcreate -q -L 320M -n lv_demo vg_cmdlab
sudo mkfs.xfs -q /dev/vg_cmdlab/lv_demo
sudo mount /dev/vg_cmdlab/lv_demo /tmp/cmdlab-lvm-note/mnt
sudo lvreduce -y -r -L 160M /dev/vg_cmdlab/lv_demo; echo "rc=$?"
sudo umount /tmp/cmdlab-lvm-note/mnt
sudo lvremove -q -y /dev/vg_cmdlab/lv_demo
sudo vgremove -q -y vg_cmdlab
sudo pvremove -q -y "$NPV"
sudo losetup -d "$NPV"
rm -rf /tmp/cmdlab-lvm-note
```

```bash
# 결과
  Physical volume "/dev/loop0" successfully created.
  Volume group "vg_cmdlab" successfully created
  Logical volume "lv_demo" created.
  File system xfs found on vg_cmdlab/lv_demo mounted at /tmp/cmdlab-lvm-note/mnt.
  File system size (320.00 MiB) is larger than the requested size (160.00 MiB).
  File system reduce is required and not supported (xfs).
rc=5
  Logical volume "lv_demo" successfully removed.
  Volume group "vg_cmdlab" successfully removed
  Labels on physical volume "/dev/loop0" successfully wiped.
```

운영 용량을 회수할 목적으로 XFS 볼륨을 줄여야 할 때는 데이터를 외부로 백업한 뒤 LV 를 삭제하고 작게 재생성해 복원합니다.

### 스냅샷 공간 고갈과 지연 병합

> CoW 공간이 100% 차면 스냅샷이 무효화되고, 원본이 열려 있는 채 병합을 걸면 다음 활성화 시점으로 미뤄집니다.

이 절은 OrbStack 커널 `dm-snapshot` 미지원으로 미실행이며 커널 문서와 `man` 원문을 근거로 정리합니다.[^orb-env] CoW 영역이 가득 차면 커널은 스냅샷을 비활성화하고 I/O 오류를 냅니다. `lvs` 의 `Attr` 5번째 자리에도 무효(`I`)가 뜹니다.[^cow-full][^lvs-man]

원본과 스냅샷이 모두 닫혀 있으면 `lvconvert --merge` 가 즉시 병합을 시작하고, 끝나면 스냅샷 LV 를 지웁니다. 반면 루트 파일시스템처럼 원본이 열려 있으면 두 LV 가 모두 닫힌 뒤 처음 활성화될 때까지 병합이 미뤄집니다.[^merge-man]



## 관련 문서

> 이어서 볼 명령어 시트와 개념·책 노트입니다.

- [리눅스 명령어 시트](../README.md) — 다른 명령어 참조 시트 목록
- [df·du 참조 시트](./df·du.md) — 확장·축소 뒤 `df -hT` 로 파일시스템 용량을 확인하는 법
- [dd 참조 시트](./dd.md) — 블록 단위 복사와 테스트용 이미지 생성
- [parted·fstab 참조 시트](./parted%C2%B7fstab.md) — 표준 GPT 파티션 생성·확장과 `/etc/fstab` 마운트 검증이 필요할 때
- [로컬 파일시스템·파티셔닝·LVM](../../filesystem/03-01.%EB%A1%9C%EC%BB%AC%20%ED%8C%8C%EC%9D%BC%EC%8B%9C%EC%8A%A4%ED%85%9C%C2%B7%ED%8C%8C%ED%8B%B0%EC%85%94%EB%8B%9D%C2%B7LVM.md) — PV·VG·LV 원리, XFS vs ext4 비교, CoW 스냅샷 설계 정본
- [키울 때는 아래 층부터 줄일 때는 위 층부터](../../../book/learning-modern-linux/05-02.%ED%82%A4%EC%9A%B8%20%EB%95%8C%EB%8A%94%20%EC%95%84%EB%9E%98%20%EC%B8%B5%EB%B6%80%ED%84%B0%20%EC%A4%84%EC%9D%BC%20%EB%95%8C%EB%8A%94%20%EC%9C%84%20%EC%B8%B5%EB%B6%80%ED%84%B0.md) — `pvmove` 제약과 LVM·파일시스템 계층 실습



## 참고 자료

> 검증 환경, 1차 매뉴얼, 각주 정의입니다.

- 검증 환경: Ubuntu 26.04.1 LTS VM(OrbStack, aarch64, 커널 `7.3.7-orbstack`) — 2026-12-30 실측
- 패키지 버전: `lvm2 2.03.31-2ubuntu3`, `xfsprogs 6.18.0-3`, `e2fsprogs 1.47.2-3ubuntu4`, `util-linux 2.41.3-3ubuntu2.2`
- 스냅샷 범위: `dm-snapshot` 미지원으로 스냅샷 마운트·`Data%`·병합은 미실행이며 `man` 원문을 근거로 적음
- [lvm(8)](https://manpages.debian.org/testing/lvm2/lvm.8.en.html) · [pvcreate(8)](https://manpages.debian.org/testing/lvm2/pvcreate.8.en.html) · [vgcreate(8)](https://manpages.debian.org/testing/lvm2/vgcreate.8.en.html) · [lvcreate(8)](https://manpages.debian.org/testing/lvm2/lvcreate.8.en.html) · [lvextend(8)](https://manpages.debian.org/testing/lvm2/lvextend.8.en.html) · [lvreduce(8)](https://manpages.debian.org/testing/lvm2/lvreduce.8.en.html) · [lvconvert(8)](https://man7.org/linux/man-pages/man8/lvconvert.8.html) · [lvs(8)](https://manpages.debian.org/testing/lvm2/lvs.8.en.html) · [lvmraid(7)](https://manpages.debian.org/testing/lvm2/lvmraid.7.en.html) · [vgreduce(8)](https://manpages.debian.org/testing/lvm2/vgreduce.8.en.html)
- [mkfs.xfs(8)](https://manpages.debian.org/testing/xfsprogs/mkfs.xfs.8.en.html) · [xfs_growfs(8)](https://man7.org/linux/man-pages/man8/xfs_growfs.8.html) · [xfs(5)](https://manpages.debian.org/testing/xfsprogs/xfs.5.en.html) · [resize2fs(8)](https://manpages.debian.org/testing/e2fsprogs/resize2fs.8.en.html)
- [Linux Kernel Documentation — Device-mapper snapshot support](https://docs.kernel.org/admin-guide/device-mapper/snapshot.html)

[^orb-env]: OrbStack `7.3.7-orbstack` 커널의 `/lib/modules/7.3.7-orbstack/kernel/drivers/md/` 에는 `dm-snapshot.ko` 가 없고 `sudo modprobe dm-snapshot` 은 `rc=1`, `sudo dmsetup targets` 는 `striped`·`linear`·`error` 만 반환했습니다(2026-12-30 실측). 로컬 `dmsetup(8)` — "targets Displays the names and versions of the currently-loaded targets."
[^lvs-man]: 로컬 `lvs(8)` (`lvm2 2.03.31`) — "5  State: (a)ctive, (h)istorical, (s)uspended, (I)nvalid snapshot, invalid (S)uspended snapshot, snapshot (m)erge failed". <https://manpages.debian.org/testing/lvm2/lvs.8.en.html>
[^lvm-exit]: 로컬 `lvm(8)` (`lvm2 2.03.31`) DIAGNOSTICS — "All tools return a status code of zero on success or non-zero on failure. ... As LVM remains under active development, the code used in a specific case occasionally changes between releases. Message text may also change." <https://manpages.debian.org/testing/lvm2/lvm.8.en.html>
[^lvm-devpath]: 로컬 `lvm(8)` (`lvm2 2.03.31`) — "Links or nodes in /dev/mapper are intended only for internal use ... Other software and scripts should use the /dev/VolumeGroupName/LogicalVolumeName format". <https://manpages.debian.org/testing/lvm2/lvm.8.en.html>
[^xfs-growfs-man]: 로컬 `xfs_growfs(8)` (`xfsprogs 6.18.0`) — "The filesystem must be mounted to be grown (see mount(8))." / "[NOTE: Only shrinking the last AG without removing it is implemented]". <https://man7.org/linux/man-pages/man8/xfs_growfs.8.html>
[^snap-man]: 로컬 `lvcreate(8)` (`lvm2 2.03.31`) — "-s|--snapshot ... COW snapshots are created when a size is specified. ... Use lvs to check how much space is used". <https://manpages.debian.org/testing/lvm2/lvcreate.8.en.html>
[^xfs-nouuid]: 로컬 `xfs(5)` (`xfsprogs 6.18.0`) — "nouuid Don't check for double mounted file systems using the file system uuid. This is useful to mount LVM snapshot volumes, and often used in combination with \"norecovery\" for mounting read-only snapshots." <https://manpages.debian.org/testing/xfsprogs/xfs.5.en.html>
[^merge-man]: 로컬 `lvconvert(8)` (`lvm2 2.03.31`) — "--mergesnapshot ... if both the origin and snapshot LVs are not open, the merge will start immediately. Otherwise, the merge will start the first time either the origin or snapshot LV are activated and both are closed. ... When the merge finishes, the merged snapshot is removed." <https://man7.org/linux/man-pages/man8/lvconvert.8.html>
[^lvextend-man]: 로컬 `lvextend(8)` (`lvm2 2.03.31`) — "-r|--resizefs Resize the fs using the fs-specific resize command. ... (--resizefs is equivalent to --fs resize.)". <https://manpages.debian.org/testing/lvm2/lvextend.8.en.html>
[^resize2fs-man]: 로컬 `resize2fs(8)` (`e2fsprogs 1.47.2`) — "If you wish to shrink an ext2 partition, first use resize2fs to shrink the size of file system. Then you may use fdisk(8) to shrink the size of the partition." <https://manpages.debian.org/testing/e2fsprogs/resize2fs.8.en.html>
[^lvreduce-man]: 로컬 `lvreduce(8)` (`lvm2 2.03.31`) — "ignore: Resize the LV without checking for or handling a file system. Warning: using ignore when reducing the LV size may destroy the file system." <https://manpages.debian.org/testing/lvm2/lvreduce.8.en.html>
[^cow-full]: Linux Kernel Documentation — Device-mapper snapshot support (`snapshot.html`) — CoW 영역이 가득 차면 스냅샷이 무효화·비활성화되어 오류를 반환함(2026-12-30, [03-01](../../filesystem/03-01.%EB%A1%9C%EC%BB%AC%20%ED%8C%8C%EC%9D%BC%EC%8B%9C%EC%8A%A4%ED%85%9C%C2%B7%ED%8C%8C%ED%8B%B0%EC%85%94%EB%8B%9D%C2%B7LVM.md) 각주 대조). <https://docs.kernel.org/admin-guide/device-mapper/snapshot.html>
[^striped-man]: 로컬 `lvcreate(8)` (`lvm2 2.03.31`) — "lvcreate -L | --size Size [m|UNIT] VG [ --type linear ] (implied)" / "lvcreate -i | --stripes Number -L | --size Size [m|UNIT] VG [ --type striped ] (implied)" / "-i|--stripes Number ... Specifies the number of stripes in a striped LV. ... -I|--stripesize Size[k|UNIT] The amount of data that is written to one device before moving to the next in a striped LV." <https://manpages.debian.org/testing/lvm2/lvcreate.8.en.html>
[^lvs-fields]: 로컬 `lvs -o help` (`lvm2 2.03.31-2ubuntu3`) — "segtype - Type of LV segment." / "stripes - Number of stripes or mirror/raid1 legs." / "stripe_size - For stripes, amount of data placed on one device before switching to the next." / "devices - Underlying devices used with starting extent numbers."
[^alloc-man]: 로컬 `lvextend(8)` (`lvm2 2.03.31`) — "normal applies common sense rules such as not placing parallel stripes on the same PV." <https://manpages.debian.org/testing/lvm2/lvextend.8.en.html>
[^linear-loss]: 로컬 `vgreduce(8)` (`lvm2 2.03.31`) — "If LVs spanned several disks, including ones that are lost, salvaging some data first may be possible by activating LVs in partial mode." / "remove any partial LVs. In this case, any LVs and dependent snapshots that were partly on the missing disks are removed completely" <https://manpages.debian.org/testing/lvm2/vgreduce.8.en.html>
[^lvmraid-man]: 로컬 `lvmraid(7)` (`lvm2 2.03.31`) — "RAID0 (striped) LVs cannot tolerate losing any devices. LV data will be lost if any devices fail." <https://manpages.debian.org/testing/lvm2/lvmraid.7.en.html>
[^xfs-stripe-man]: 로컬 `mkfs.xfs(8)` (`xfsprogs 6.18.0`) — "mkfs.xfs will automatically query the block device for appropriate sunit and swidth values if the block device and the filesystem size would be larger than 1GB." <https://manpages.debian.org/testing/xfsprogs/mkfs.xfs.8.en.html> / `xfsprogs v6.18.0` `mkfs/xfs_mkfs.c:3582` (`cfg->dblocks < GIGABYTES(1, cfg->blocklog)`, 같은 파일 22행에서 `1 << 30`). <https://git.kernel.org/pub/scm/fs/xfs/xfsprogs-dev.git/plain/mkfs/xfs_mkfs.c?h=v6.18.0>
