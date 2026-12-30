---
title: parted·fstab 참조 시트
tags: [linux, cheatsheet, parted, gpt, fstab, lsblk, blkid, findmnt, mount, umount, mkfs, ext4, xfs, storage, cli, reference]
status: draft
source:
  - Ubuntu 26.04.1 LTS VM `parted(8)`·`lsblk(8)`·`blkid(8)`·`findmnt(8)`·`mount(8)`·`umount(8)`·`losetup(8)`·`resize2fs(8)`·`xfs_growfs(8)`·`fstab(5)`·`systemd.mount(5)`·`systemd-fstab-generator(8)`·`systemd.special(7)` `man` 원문 및 `--help` 출력
  - https://manpages.debian.org/testing/parted/parted.8.en.html
  - https://man7.org/linux/man-pages/man5/fstab.5.html
  - https://man7.org/linux/man-pages/man8/mount.8.html
  - https://man7.org/linux/man-pages/man8/blkid.8.html
  - https://manpages.debian.org/testing/util-linux/findmnt.8.en.html
  - https://www.freedesktop.org/software/systemd/man/latest/systemd.mount.html
  - https://manpages.debian.org/testing/e2fsprogs/resize2fs.8.en.html
  - https://man7.org/linux/man-pages/man8/xfs_growfs.8.html
related:
  - ../README.md
  - ./df%C2%B7du.md
  - ./dd.md
  - ../../filesystem/03-01.%EB%A1%9C%EC%BB%AC%20%ED%8C%8C%EC%9D%BC%EC%8B%9C%EC%8A%A4%ED%85%9C%C2%B7%ED%8C%8C%ED%8B%B0%EC%85%94%EB%8B%9D%C2%B7LVM.md
  - ../../../book/learning-modern-linux/05-02.%ED%82%A4%EC%9A%B8%20%EB%95%8C%EB%8A%94%20%EC%95%84%EB%9E%98%20%EC%B8%B5%EB%B6%80%ED%84%B0%20%EC%A4%84%EC%9D%BC%20%EB%95%8C%EB%8A%94%20%EC%9C%84%20%EC%B8%B5%EB%B6%80%ED%84%B0.md
updated: 2026-12-30
---

# parted·fstab 참조 시트

---

> GPT 파티션 생성·정렬 확인(`parted`·`lsblk`)부터 포맷·마운트(`mkfs`·`blkid`·`findmnt`·`mount`), `/etc/fstab` 검증, 파티션·파일시스템 확장(`resizepart`·`xfs_growfs`·`resize2fs`)까지 루프백 디스크 실측 예제로 모았습니다.

## 개요

> 디스크에 파티션과 파일시스템을 만들고 부팅 마운트 설정을 적용하기 전에 검증하는 명령 묶음입니다.

`parted` 는 GNU parted 소속입니다. `lsblk`·`blkid`·`findmnt`·`mount`·`umount`·`losetup` 은 `util-linux`(`mount` 패키지 포함)에 들어 있습니다. `mkfs.ext4`·`resize2fs` 는 `e2fsprogs`, `mkfs.xfs`·`xfs_growfs` 는 `xfsprogs` 소속입니다. 파일시스템 4종 이론 비교와 MBR 대 GPT 원리는 [로컬 파일시스템·파티셔닝·LVM](../../filesystem/03-01.%EB%A1%9C%EC%BB%AC%20%ED%8C%8C%EC%9D%BC%EC%8B%9C%EC%8A%A4%ED%85%9C%C2%B7%ED%8C%8C%ED%8B%B0%EC%85%94%EB%8B%9D%C2%B7LVM.md)에서 다룹니다.

이 시트는 OrbStack Ubuntu 26.04.1 LTS(aarch64) VM 에서 실측했습니다. 대상은 루프백 이미지와 임시 fstab 파일입니다. `xfsprogs` 6.18 은 300MB 를 넘는 볼륨에만 `mkfs.xfs` 를 허용합니다. 비-systemd 환경에서는 리로드 절차가 다릅니다.[^env-diff]



## 핵심 문법

> 대상 블록 장치나 마운트 경로를 고르고, 하위 명령이나 옵션으로 파티션·조회·검증·확장 동작을 정합니다.

```bash
# 호출 형태 (--help 의 Usage 줄)
parted [OPTION]... [DEVICE [COMMAND [PARAMETERS]...]...]
lsblk [options] [<device> ...]
blkid --label <label> | --uuid <uuid>
findmnt [options] <device> | <mountpoint>
mount [options] <source> <directory>
umount [options] <source> | <directory>

# GPT 라벨과 파티션을 만들고 정렬을 확인한다 (GPT 파티션 생성과 정렬 확인)
sudo parted -s "$LOOP" mklabel gpt
sudo parted -s "$LOOP" mkpart data ext4 1MiB 128MiB
sudo parted -s "$LOOP" unit MiB print
sudo parted -s "$LOOP" align-check optimal 1
lsblk -f "$LOOP"

# 파일시스템 포맷 뒤 UUID 와 마운트 상태를 조회한다 (포맷과 UUID·마운트 확인)
sudo mkfs.ext4 -q "${LOOP}p1"
sudo mkfs.xfs -q "${LOOP}p2"
sudo blkid "${LOOP}p1" "${LOOP}p2"
sudo mount "${LOOP}p1" /tmp/cmdlab-parted/mnt1
findmnt -T /tmp/cmdlab-parted/mnt2
lsblk -o NAME,FSTYPE,SIZE,UUID,MOUNTPOINT "$LOOP"

# 임시 fstab 을 검증하고 마운트한다 (fstab 작성과 적용 전 검증)
sudo findmnt --verify --tab-file /tmp/cmdlab-parted/fstab
sudo mount -a -T /tmp/cmdlab-parted/fstab

# 이미지와 끝 파티션을 키운 뒤 파일시스템을 확장한다 (파티션과 파일시스템 확장)
sudo losetup -c "$LOOP"
sudo parted -s --fix "$LOOP" resizepart 2 100%
sudo xfs_growfs /tmp/cmdlab-parted/mnt2
sudo parted -s "$LOOP" rm 2
sudo resize2fs "${LOOP}p1"

# 마운트와 루프 장치를 해제한다 (실습 정리)
sudo umount /tmp/cmdlab-parted/mnt1
sudo losetup -d "$LOOP"
```

### /etc/fstab 여섯 필드

> `/etc/fstab` 은 공백으로 나눈 여섯 필드로 부팅 시 마운트할 장치와 옵션을 선언합니다.[^fstab-fields]

```bash
# 형식: <fs_spec>  <fs_file>  <fs_vfstype>  <fs_mntops>  <fs_freq>  <fs_passno>
# 예시: UUID=...   /data      ext4          defaults,noatime,nofail  0  2
#
# 필드 순서   이름          뜻
# 1           fs_spec       장치·UUID=·LABEL=·PARTUUID=·PARTLABEL=. 탐지 순서 영향을 피해 UUID= 권장
# 2           fs_file       마운트 지점 경로. swap 은 none
# 3           fs_vfstype    파일시스템 종류(ext4, xfs, btrfs, tmpfs, nfs 등)
# 4           fs_mntops     쉼표로 구분한 마운트 옵션 목록
# 5           fs_freq       dump(8) 백업 여부. 기본값 0(미대상)
# 6           fs_passno     부팅 fsck(8) 순서. 루트 1, 기타 2, 생략 0(XFS 는 0 권장)
#
# 핵심 옵션            뜻
# defaults             rw, suid, dev, exec, auto, nouser, async 기본 묶음
# noatime              읽기 시 inode 접근 시각 갱신 생략(nodiratime 포함)
# nofail               장치 부재·실패 시 부팅을 막지 않고 계속 진행(systemd Wants= 완화)
# x-systemd.automount  부팅 때 바로 붙이지 않고 경로 첫 접근 시 자동 마운트 유닛 생성
```

`defaults` 의 실제 기본 옵션 집합은 커널과 파일시스템 종류에 따라 달라질 수 있습니다.[^mount-opts]



## 종료 코드

> `parted`·`findmnt`·`blkid` 는 성공 시 0, 실패 시 1·2 를 돌려주며 `mount` 는 비트 OR 조합 코드를 씁니다.[^exit-codes]

```bash
# parted
# 0  명령 성공
# 1  장치 접근 실패·오류 (실측)
sudo parted -s /dev/nonexistent print; echo $?

# findmnt
# 0  표시할 마운트 존재 또는 --verify 오류 없음(경고만 있어도 0)
# 1  필터 결과 없음·경로 부재·--verify 오류 검출
findmnt /nonexistent; echo $?

# mount (비트를 OR 로 결합. mount -a 는 전부 성공 0, 전부 실패 32, 일부 성공 64)
# 0   성공
# 1   잘못된 호출 또는 권한 부족
# 32  마운트 실패
sudo mount --badopt; echo $?
sudo mount /dev/nonexistent /mnt; echo $?

# blkid
# 0  장치·토큰 발견
# 2  토큰·장치 미발견 또는 식별 불가
# 4  사용법 등 기타 오류
sudo blkid /dev/nonexistent; echo $?
```

```bash
Error: Could not stat device /dev/nonexistent - No such file or directory.
1
1
mount: unrecognized option '--badopt'
Try 'mount --help' for more information.
1
mount: /mnt: special device /dev/nonexistent does not exist.
       dmesg(1) may have more information after failed mount system call.
32
2
```

`findmnt /nonexistent` 와 `blkid /dev/nonexistent` 는 문구 없이 종료 코드 `1`·`2` 만 돌려줬습니다.



## 유스케이스

> 예는 위에서 아래로 한 번에 따라 치게 구성했으며, 실제 디스크와 `/etc/fstab` 은 건드리지 않습니다.

### 실습 준비

> 아래 블록을 실행하면 이 시트의 예가 쓰는 전용 폴더와 512MiB 희소 루프백 디스크가 준비됩니다.

패키지가 없으면 먼저 `sudo apt-get -o DPkg::Lock::Timeout=120 update` 를 실행합니다. 이어서 `sudo apt-get -o DPkg::Lock::Timeout=120 install -y parted xfsprogs e2fsprogs` 로 설치합니다. 모든 실습 파일은 `/tmp/cmdlab-parted/` 아래에만 만듭니다.

```bash
# 「GPT 파티션 생성과 정렬 확인」 부터 여러 곳이 쓰는 마운트 폴더와 512MiB 희소 이미지
#   truncate -s 512M   빈 구멍 파일 크기를 512MiB 로 지정한다. xfsprogs 6.18 의 300MB 하한을 넘긴다
#   losetup --find     사용 중이지 않은 루프 장치를 고른다
#   losetup --show     할당한 장치 경로(/dev/loopN)를 표준 출력으로 찍는다
#   losetup -P         연결 시 커널이 파티션 테이블을 자동 스캔한다 (--partscan)
mkdir -p /tmp/cmdlab-parted/{mnt1,mnt2}
truncate -s 512M /tmp/cmdlab-parted/disk.img
LOOP=$(sudo losetup --find --show -P /tmp/cmdlab-parted/disk.img)
echo "$LOOP"    # /dev/loop0
```

루프 장치 번호는 이미 사용 중인 장치가 있으면 `/dev/loop1` 등으로 달라집니다.

### GPT 파티션 생성과 정렬 확인

> `parted` 로 GPT 테이블과 파티션 두 개를 만들고, 최적 정렬과 `lsblk` 인식을 확인합니다.

```bash
# GPT 라벨과 ext4·xfs 용도 표식을 가진 파티션 두 개를 만든다
#   parted -s             대화형 프롬프트 없이 스크립트 모드로 실행한다 (--script)
#   parted mklabel gpt    디스크에 새 GPT 파티션 테이블을 즉시 기록한다
#   parted mkpart         시작·끝 위치로 파티션을 만든다. GPT 첫 인자는 파티션 이름이다
#   udevadm settle        udev 가 /dev/loopNp1·p2 노드를 만들 때까지 기다린다
#   parted unit MiB       위치와 크기를 MiB 단위로 출력·해석한다
#   parted print          파티션 테이블을 표시한다
sudo parted -s "$LOOP" mklabel gpt
sudo parted -s "$LOOP" mkpart data ext4 1MiB 128MiB
sudo parted -s "$LOOP" mkpart logs xfs 128MiB 100%
sudo udevadm settle
sudo parted -s "$LOOP" unit MiB print
sudo udevadm settle
```

```bash
Model: Loopback device (loopback)
Disk /dev/loop0: 512MiB
Sector size (logical/physical): 512B/512B
Partition Table: gpt
Disk Flags: 

Number  Start    End     Size    File system  Name  Flags
 1      1.00MiB  128MiB  127MiB               data
 2      128MiB   511MiB  383MiB               logs
```

`File system` 열이 비어 있는 이유는 `mkpart` 가 실제 파일시스템을 만들지 않기 때문입니다.

```bash
# 두 파티션의 최적 정렬 여부를 확인하고 파일시스템 열을 조회한다
#   parted align-check optimal N   N 번 파티션의 최적 정렬 충족 시 0 을 돌려준다
#   lsblk -f                       파일시스템·라벨·UUID·마운트 지점을 함께 찍는다 (--fs)
sudo parted -s "$LOOP" align-check optimal 1; echo $?
sudo parted -s "$LOOP" align-check optimal 2; echo $?
sudo udevadm settle
lsblk -f "$LOOP"
```

```bash
0
0
NAME      FSTYPE FSVER LABEL UUID FSAVAIL FSUSE% MOUNTPOINTS
loop0                                            
├─loop0p1                                        
└─loop0p2                                        
```

두 파티션 모두 `1MiB` 경계에서 시작해 `align-check optimal` 종료 코드가 `0` 입니다.

### 포맷과 UUID·마운트 확인

> 각 파티션을 ext4·XFS 로 포맷하고, `blkid`·`findmnt`·`lsblk` 로 UUID 와 마운트 상태를 확인합니다.

```bash
# 실제 파일시스템을 생성하고 UUID·종류·파티션 이름을 조회한다
#   mkfs.ext4 -q   진행 출력을 줄여 ext4 파일시스템을 만든다
#   mkfs.xfs -q    진행 출력을 줄여 XFS 파일시스템을 만든다
#   blkid          블록 장치의 UUID·TYPE·PARTLABEL 메타데이터를 직접 읽어 찍는다
sudo mkfs.ext4 -q "${LOOP}p1"
sudo mkfs.xfs -q "${LOOP}p2"
sudo blkid "${LOOP}p1" "${LOOP}p2"
```

```bash
/dev/loop0p1: UUID="d0bcf40c-5f6a-4d27-b809-acbc87750b40" BLOCK_SIZE="4096" TYPE="ext4" PARTLABEL="data" PARTUUID="6ce5035e-1058-4b70-b4c8-4bf95763c4e2"
/dev/loop0p2: UUID="0f02de2a-e9e3-479e-9858-6fd2ba7a4099" BLOCK_SIZE="512" TYPE="xfs" PARTLABEL="logs" PARTUUID="a358c2d5-3598-4668-b6ec-35b05c5deace"
```

UUID 와 PARTUUID 는 `mkfs` 와 `mkpart` 을 실행할 때마다 새로 발급됩니다.

```bash
# 두 파티션을 마운트하고 경로별 마운트 정보와 지정 열을 확인한다
#   findmnt -T   지정 경로가 속한 마운트 지점을 찾는다 (--target)
#   lsblk -o     출력할 열 목록을 쉼표로 고른다 (--output)
sudo mount "${LOOP}p1" /tmp/cmdlab-parted/mnt1
sudo mount "${LOOP}p2" /tmp/cmdlab-parted/mnt2
findmnt -T /tmp/cmdlab-parted/mnt2
lsblk -o NAME,FSTYPE,SIZE,UUID,MOUNTPOINT "$LOOP"
```

```bash
TARGET                  SOURCE       FSTYPE OPTIONS
/tmp/cmdlab-parted/mnt2 /dev/loop0p2 xfs    rw,relatime,inode64,logbufs=8,logbsize=32k,noquota
NAME      FSTYPE  SIZE UUID                                 MOUNTPOINT
loop0             512M                                      
├─loop0p1 ext4    127M d0bcf40c-5f6a-4d27-b809-acbc87750b40 /tmp/cmdlab-parted/mnt1
└─loop0p2 xfs     383M 0f02de2a-e9e3-479e-9858-6fd2ba7a4099 /tmp/cmdlab-parted/mnt2
```

좁은 80칸 터미널에서는 `OPTIONS` 와 `MOUNTPOINT` 끝이 잘릴 수 있습니다.

### fstab 작성과 적용 전 검증

> 임시 `/tmp/cmdlab-parted/fstab` 에 `UUID=` 항목을 써서 `findmnt --verify` 로 정상·경고·오류를 구분하고 `mount -T` 로 시험합니다.

운영에서는 `/etc/fstab` 수정 뒤 `sudo systemctl daemon-reload` 와 `sudo mount -a` 를 실행합니다. 여기서는 실제 파일을 건드리지 않습니다.

```bash
# blkid 에서 UUID 값만 뽑아 임시 fstab 을 작성하고 검증한다
#   blkid -s UUID           UUID 태그만 남긴다 (--match-tag)
#   blkid -o value          태그 이름 없이 값만 출력한다 (--output)
#   findmnt --verify        마운트 없이 구문·장치·종류 정합성을 점검한다 (-x)
#   findmnt --tab-file      /etc/fstab 대신 지정 파일을 읽는다 (-F)
#   findmnt --verbose       --verify 단계별 통과 항목을 함께 출력한다
UUID1=$(sudo blkid -s UUID -o value "${LOOP}p1")
UUID2=$(sudo blkid -s UUID -o value "${LOOP}p2")
cat > /tmp/cmdlab-parted/fstab <<EOF
UUID=$UUID1 /tmp/cmdlab-parted/mnt1 ext4 defaults,noatime,nofail 0 2
UUID=$UUID2 /tmp/cmdlab-parted/mnt2 xfs  defaults,noatime,nofail 0 0
EOF
sudo findmnt --verify --tab-file /tmp/cmdlab-parted/fstab; echo $?
sudo findmnt --verify --tab-file /tmp/cmdlab-parted/fstab --verbose
```

```bash
Success, no errors or warnings detected
0
/tmp/cmdlab-parted/mnt1
   [ ] target exists
   [ ] VFS options: noatime
   [ ] userspace options: nofail
   [ ] UUID=d0bcf40c-5f6a-4d27-b809-acbc87750b40 translated to /dev/loop0p1
   [ ] source /dev/loop0p1 exists
   [ ] FS type is ext4
/tmp/cmdlab-parted/mnt2
   [ ] target exists
   [ ] VFS options: noatime
   [ ] userspace options: nofail
   [ ] UUID=0f02de2a-e9e3-479e-9858-6fd2ba7a4099 translated to /dev/loop0p2
   [ ] source /dev/loop0p2 exists
   [ ] FS type is xfs
Success, no errors or warnings detected
```

이어서 파일시스템 종류 오타(경고)와 없는 경로·UUID(오류)의 종료 코드 차이를 확인합니다.

```bash
# 종류 불일치는 경고([W])만 내고 종료 코드 0 이다
printf 'UUID=%s /tmp/cmdlab-parted/mnt1 xfs defaults,nofail 0 0\n' "$UUID1" \
  > /tmp/cmdlab-parted/fstab-warn
sudo findmnt --verify --tab-file /tmp/cmdlab-parted/fstab-warn 2>&1; echo $?

# 존재하지 않는 마운트 지점과 UUID 는 오류([E])와 종료 코드 1 을 낸다
printf 'UUID=00000000-0000-0000-0000-000000000000 /tmp/cmdlab-parted/no-dir ext4 defaults,badopt 0 2\n' \
  > /tmp/cmdlab-parted/fstab-err
sudo findmnt --verify --tab-file /tmp/cmdlab-parted/fstab-err 2>&1; echo $?
```

```bash

0 parse errors, 0 errors, 1 warning
/tmp/cmdlab-parted/mnt1
   [W] xfs does not match with on-disk ext4
0

0 parse errors, 2 errors, 0 warnings
/tmp/cmdlab-parted/no-dir
   [E] unreachable on boot required target: No such file or directory
   [E] unreachable on boot required source: UUID=00000000-0000-0000-0000-000000000000
1
```

파이프나 `2>&1` 에서는 버퍼 없는 stderr 요약 줄이 먼저 찍히며, 터미널에서는 `[W]`·`[E]` 줄이 먼저 나옵니다. `badopt` 같은 모르는 옵션 이름은 `findmnt --verify` 가 잡지 못했습니다. 검증 뒤에는 실제 마운트 시험으로 최종 확인합니다.

```bash
# 언마운트 뒤 임시 fstab 기준으로 전체 마운트해 noatime 반영을 확인한다
#   mount -a   fstab 의 모든 항목을 붙인다(noauto 제외) (--all)
#   mount -T   /etc/fstab 대신 지정 파일을 읽는다 (--fstab)
sudo umount /tmp/cmdlab-parted/mnt1 /tmp/cmdlab-parted/mnt2
sudo mount -a -T /tmp/cmdlab-parted/fstab
findmnt -T /tmp/cmdlab-parted/mnt1
findmnt -T /tmp/cmdlab-parted/mnt2
```

```bash
TARGET                  SOURCE       FSTYPE OPTIONS
/tmp/cmdlab-parted/mnt1 /dev/loop0p1 ext4   rw,noatime
TARGET                  SOURCE       FSTYPE OPTIONS
/tmp/cmdlab-parted/mnt2 /dev/loop0p2 xfs    rw,noatime,inode64,logbufs=8,logbsize=32k,noquota
```

처음 `mount` 결과의 `relatime` 이 임시 fstab 옵션대로 `noatime` 으로 바뀌었습니다.

### 파티션과 파일시스템 확장

> 디스크 용량을 640MiB 로 늘린 뒤 끝 파티션 XFS 를 `xfs_growfs` 로, 이어서 2번을 지운 1번 ext4 를 `resize2fs` 로 키웁니다.

```bash
# 이미지와 루프 장치 용량을 키운 뒤 2번 파티션(XFS)과 파일시스템을 확장한다
#   losetup -c              루프 드라이버가 뒷단 파일의 새 크기를 다시 읽게 한다 (--set-capacity)
#   parted --fix            스크립트 모드에서 GPT 백업 헤더 확장 질문에 자동 Fix 로 답한다 (-f)
#   parted resizepart N E   N 번 파티션 끝 위치만 E 로 바꾼다. 파일시스템은 건드리지 않는다
#   xfs_growfs              마운트된 XFS 파일시스템을 파티션 끝까지 온라인 확장한다
df -hT /tmp/cmdlab-parted/mnt2
truncate -s 640M /tmp/cmdlab-parted/disk.img
sudo losetup -c "$LOOP"
sudo umount /tmp/cmdlab-parted/mnt2
sudo parted -s --fix "$LOOP" resizepart 2 100%
sudo udevadm settle
sudo mount "${LOOP}p2" /tmp/cmdlab-parted/mnt2
sudo xfs_growfs /tmp/cmdlab-parted/mnt2
df -hT /tmp/cmdlab-parted/mnt2
```

```bash
Filesystem     Type  Size  Used Avail Use% Mounted on
/dev/loop0p2   xfs   319M   26M  294M   9% /tmp/cmdlab-parted/mnt2
Warning: Not all of the space available to /dev/loop0 appears to be used, you can fix the GPT to use all of the space (an extra 262144 blocks) or continue with the current setting? 
Fixing, due to --fix
meta-data=/dev/loop0p2           isize=512    agcount=4, agsize=24512 blks
         =                       sectsz=512   attr=2, projid32bit=1
         =                       crc=1        finobt=1, sparse=1, rmapbt=1
         =                       reflink=1    bigtime=1 inobtcount=1 nrext64=1
         =                       exchange=0   metadir=0
data     =                       bsize=4096   blocks=98048, imaxpct=25
         =                       sunit=0      swidth=0 blks
naming   =version 2              bsize=4096   ascii-ci=0, ftype=1, parent=0
log      =internal log           bsize=4096   blocks=16384, version=2
         =                       sectsz=512   sunit=0 blks, lazy-count=1
realtime =none                   extsz=4096   blocks=0, rtextents=0
         =                       rgcount=0    rgsize=0 extents
         =                       zoned=0      start=0 reserved=0
data blocks changed from 98048 to 131067
Filesystem     Type  Size  Used Avail Use% Mounted on
/dev/loop0p2   xfs   448M   29M  420M   7% /tmp/cmdlab-parted/mnt2
```

`xfs_growfs` 인자는 마운트된 디렉터리이며, XFS 크기가 `319M` 에서 `448M` 로 늘었습니다.[^xfs-growfs] 마운트 중인 파티션에 `parted -s resizepart` 를 치면 사용 중 경고에 걸려 종료 코드 `1` 로 멈추므로 언마운트 뒤 확장했습니다.

```bash
# 2번 파티션을 삭제해 뒷공간을 열고 1번 파티션(ext4)을 온라인 확장한다
#   parted rm N   N 번 파티션을 테이블에서 지운다
#   resize2fs     ext4 파일시스템을 파티션 크기에 맞춘다. 마운트 중에는 온라인 확장한다
df -hT /tmp/cmdlab-parted/mnt1
sudo umount /tmp/cmdlab-parted/mnt1 /tmp/cmdlab-parted/mnt2
sudo parted -s "$LOOP" rm 2
sudo parted -s "$LOOP" resizepart 1 100%
sudo udevadm settle
sudo mount "${LOOP}p1" /tmp/cmdlab-parted/mnt1
sudo resize2fs "${LOOP}p1"
df -hT /tmp/cmdlab-parted/mnt1
```

```bash
Filesystem     Type  Size  Used Avail Use% Mounted on
/dev/loop0p1   ext4  115M  152K  106M   1% /tmp/cmdlab-parted/mnt1
resize2fs 1.47.2 (1-Jan-2025)
Filesystem at /dev/loop0p1 is mounted on /tmp/cmdlab-parted/mnt1; on-line resizing required
old_desc_blocks = 1, new_desc_blocks = 1
The filesystem on /dev/loop0p1 is now 163579 (4k) blocks long.

Filesystem     Type  Size  Used Avail Use% Mounted on
/dev/loop0p1   ext4  596M  152K  566M   1% /tmp/cmdlab-parted/mnt1
```

`resize2fs` 는 블록 장치(`${LOOP}p1`)를 인자로 받습니다. ext4 크기가 `115M` 에서 `596M` 로 늘었습니다.[^resize2fs]

### 실습 정리

```bash
# 마운트를 풀고 루프 장치를 뗀 뒤 실습 폴더를 지운다
#   losetup -d   루프 장치와 이미지 파일의 연결을 해제한다 (--detach)
sudo umount /tmp/cmdlab-parted/mnt1
sudo losetup -d "$LOOP"
rm -rf /tmp/cmdlab-parted
```



## 주의사항과 동작 원리

### parted 즉시 반영과 파티션 이름

> `parted` 는 저장 명령 없이 입력 즉시 디스크를 고치며, GPT 에서 `mkpart` 첫 인자는 파일시스템 종류가 아니라 파티션 이름입니다.

`fdisk` 와 달리 `parted` 는 `w` 같은 별도 저장 단계 없이 `mklabel`·`mkpart`·`rm` 을 디스크에 바로 반영합니다. 아래 블록은 「실습 정리」 뒤에도 단독으로 돌아갑니다.

```bash
# 단독 임시 디스크에 mkpart primary ext4 를 실행해 이름과 포맷 여부를 확인한다
mkdir -p /tmp/cmdlab-parted-trap1
truncate -s 64M /tmp/cmdlab-parted-trap1/disk.img
TLOOP=$(sudo losetup --find --show -P /tmp/cmdlab-parted-trap1/disk.img)
sudo parted -s "$TLOOP" mklabel gpt
sudo parted -s "$TLOOP" mkpart primary ext4 1MiB 63MiB
sudo udevadm settle
sudo parted -s "$TLOOP" unit MiB print
sudo udevadm settle
sudo blkid "${TLOOP}p1"
lsblk -o NAME,SIZE,FSTYPE,PARTLABEL "$TLOOP"
sudo losetup -d "$TLOOP"
rm -rf /tmp/cmdlab-parted-trap1
```

```bash
Model: Loopback device (loopback)
Disk /dev/loop0: 64.0MiB
Sector size (logical/physical): 512B/512B
Partition Table: gpt
Disk Flags: 

Number  Start    End      Size     File system  Name     Flags
 1      1.00MiB  63.0MiB  62.0MiB               primary

/dev/loop0p1: PARTLABEL="primary" PARTUUID="44e07adf-a9aa-437f-810e-52b705e4e99c"
NAME      SIZE FSTYPE PARTLABEL
loop0      64M        
└─loop0p1  62M        primary
```

`primary` 는 파티션 유형이 아니라 `PARTLABEL` 이름으로 들어갔고, `FSTYPE` 은 비어 있습니다.[^parted-mkpart] 실행 전에 `lsblk` 로 대상 장치를 확인하고 `mkfs` 로 별도 포맷해야 합니다.

### 장치명 대신 UUID와 nofail

> `/dev/sdb1` 같은 장치명은 부팅 탐지 순서에 따라 바뀔 수 있고, `nofail` 이 빠진 보조 디스크가 사라지면 부팅이 `emergency.target` 으로 멈출 수 있습니다.

`fstab(5)` 는 하드웨어 추가·제거에 따라 장치명이 바뀔 수 있어 `UUID=` 나 `LABEL=` 사용을 권고합니다.[^fstab-uuid] 아래 블록은 단독 임시 파일로 `UUID=` 와 존재하지 않는 장치 경로 `/dev/sdz9` 검증 결과를 비교합니다.

```bash
# 단독 임시 디스크로 UUID 항목과 없는 장치명 항목의 findmnt --verify 결과를 비교한다
mkdir -p /tmp/cmdlab-parted-trap2/mnt
truncate -s 64M /tmp/cmdlab-parted-trap2/disk.img
ULOOP=$(sudo losetup --find --show -P /tmp/cmdlab-parted-trap2/disk.img)
sudo parted -s "$ULOOP" mklabel gpt mkpart data ext4 1MiB 63MiB
sudo udevadm settle
sudo mkfs.ext4 -q "${ULOOP}p1"
TUUID=$(sudo blkid -s UUID -o value "${ULOOP}p1")
printf 'UUID=%s /tmp/cmdlab-parted-trap2/mnt ext4 defaults,noatime,nofail 0 2\n' "$TUUID" \
  > /tmp/cmdlab-parted-trap2/fstab
sudo findmnt --verify --tab-file /tmp/cmdlab-parted-trap2/fstab; echo $?
printf '/dev/sdz9 /tmp/cmdlab-parted-trap2/mnt ext4 defaults 0 2\n' \
  > /tmp/cmdlab-parted-trap2/fstab-dev
sudo findmnt --verify --tab-file /tmp/cmdlab-parted-trap2/fstab-dev 2>&1; echo $?
sudo losetup -d "$ULOOP"
rm -rf /tmp/cmdlab-parted-trap2
```

```bash
Success, no errors or warnings detected
0

0 parse errors, 0 errors, 2 warnings
/tmp/cmdlab-parted-trap2/mnt
   [W] unreachable source: /dev/sdz9: No such file or directory
   [W] cannot detect on-disk filesystem type (No such file or directory)
0
```

여기서는 `/dev/sdz9` 도 `[W]` 로만 찍혀 종료 코드가 `0` 입니다. `findmnt --verify` 는 `[W]` 줄까지 확인해야 합니다. `nofail` 없는 로컬 마운트가 실패하면 systemd 는 `emergency.target` 으로 넘어갑니다.[^systemd-nofail]

### fstab 수정 뒤 daemon-reload

> `/etc/fstab` 을 고친 뒤 `systemctl daemon-reload` 를 건너뛰면 systemd 가 옛 `.mount` 유닛 상태를 유지합니다.

`systemd-fstab-generator` 는 부팅과 리로드 때 `/etc/fstab` 을 유닛으로 바꿉니다.[^fstab-gen] 아래 읽기 전용 블록으로 생성기와 활성 항목 수를 확인합니다.

```bash
# 생성기 위치와 현재 /etc/fstab 활성 줄 수, 구문 검증 결과를 읽기 전용으로 확인한다
ls -1 /usr/lib/systemd/system-generators/systemd-fstab-generator
awk '!/^(#|$)/{c++} END{print c+0}' /etc/fstab
sudo findmnt --verify; echo $?
```

```bash
/usr/lib/systemd/system-generators/systemd-fstab-generator
0
Success, no errors or warnings detected
0
```

이 VM 의 `/etc/fstab` 은 비어 있어 추가 시험은 하지 않았습니다. 운영 반영 순서는 `findmnt --verify` → `systemctl daemon-reload` → `mount -a` 입니다.



## 관련 문서

> 이 시트와 이어지는 명령어 시트, 개념 정본, 책 노트입니다.

- [리눅스 명령어 시트](../README.md) — 다른 명령어 시트 목록
- [df·du 참조 시트](./df%C2%B7du.md) — 마운트된 파일시스템 사용량과 디렉터리 크기 조회
- [dd 참조 시트](./dd.md) — 블록 단위 이미지 복사와 디스크 입출력
- [lvm 참조 시트](./lvm.md) — 파티션 대신 PV·VG·LV 로 유연하게 용량을 늘리고 관리할 때
- [로컬 파일시스템·파티셔닝·LVM](../../filesystem/03-01.%EB%A1%9C%EC%BB%AC%20%ED%8C%8C%EC%9D%BC%EC%8B%9C%EC%8A%A4%ED%85%9C%C2%B7%ED%8C%8C%ED%8B%B0%EC%85%94%EB%8B%9D%C2%B7LVM.md) — 파일시스템 4종 이론, MBR 대 GPT 비교, LVM 계층 정본
- [키울 때는 아래 층부터 줄일 때는 위 층부터](../../../book/learning-modern-linux/05-02.%ED%82%A4%EC%9A%B8%20%EB%95%8C%EB%8A%94%20%EC%95%84%EB%9E%98%20%EC%B8%B5%EB%B6%80%ED%84%B0%20%EC%A4%84%EC%9D%BC%20%EB%95%8C%EB%8A%94%20%EC%9C%84%20%EC%B8%B5%EB%B6%80%ED%84%B0.md) — 파티션 확장·emergency 셸 복구 맥락



## 참고 자료

> 검증 환경과 근거 `man` 원문입니다.

- 검증 환경: Ubuntu 26.04.1 LTS VM(OrbStack, aarch64), 2026-12-30 실측
- 도구 버전: `parted` `3.6-6ubuntu0.1`, `util-linux`·`mount` `2.41.3-3ubuntu2.2`
- 파일시스템·시스템 버전: `e2fsprogs` `1.47.2-3ubuntu4`, `xfsprogs` `6.18.0-3`, `systemd` `259.9-0ubuntu0.1`
- [parted(8) — Debian manpages](https://manpages.debian.org/testing/parted/parted.8.en.html)
- [fstab(5) — Linux man-pages](https://man7.org/linux/man-pages/man5/fstab.5.html)
- [mount(8) — Linux man-pages](https://man7.org/linux/man-pages/man8/mount.8.html)
- [blkid(8) — Linux man-pages](https://man7.org/linux/man-pages/man8/blkid.8.html)
- [findmnt(8) — Debian manpages](https://manpages.debian.org/testing/util-linux/findmnt.8.en.html)
- [systemd.mount(5) — freedesktop.org](https://www.freedesktop.org/software/systemd/man/latest/systemd.mount.html)
- [resize2fs(8) — Debian manpages](https://manpages.debian.org/testing/e2fsprogs/resize2fs.8.en.html)
- [xfs_growfs(8) — Linux man-pages](https://man7.org/linux/man-pages/man8/xfs_growfs.8.html)

[^env-diff]: Ubuntu 26.04.1 VM 실측에서 `mkfs.xfs` 6.18.0 은 128M 이미지에 `Filesystem must be larger than 300MB.` 오류와 종료 코드 `1` 을 반환했습니다. `systemd-fstab-generator(8)` 는 systemd 기반 배포판 전용입니다.
[^fstab-fields]: Ubuntu 26.04.1 `fstab(5)` — "The fifth field (fs_freq). This field is used by dump(8) ... Defaults to zero (don’t dump) if not present." / "The sixth field (fs_passno). This field is used by fsck(8) ... The root filesystem should be specified with a fs_passno of 1. Other filesystems should have a fs_passno of 2. ... Defaults to zero (don’t check the filesystem) if not present."
[^mount-opts]: Ubuntu 26.04.1 `mount(8)` — "defaults: Use the default options: rw, suid, dev, exec, auto, nouser, and async. Note that the real set of all default mount options depends on the kernel and filesystem type." / "noatime: ... implies nodiratime."
[^exit-codes]: Ubuntu 26.04.1 `findmnt(8)` — "The exit value is 0 if there is something to display, or 1 on any error". `mount(8)` — "mount has the following exit status values (the bits can be ORed): 0 success, 1 incorrect invocation or permissions, ... 32 mount failure, 64 some mount succeeded. The command mount -a returns 0 (all succeeded), 32 (all failed), or 64 (some failed, some succeeded)." `blkid(8)` — "0 ... found", "2 ... not found", "4 ... usage or other errors". `parted(8)` 에는 EXIT STATUS 절이 없어 코드 1 은 실측입니다.
[^xfs-growfs]: Ubuntu 26.04.1 `xfs_growfs(8)` — "The filesystem must be mounted to be grown (see mount(8))."
[^resize2fs]: Ubuntu 26.04.1 `resize2fs(8)` — "The resize2fs program does not manipulate the size of partitions. If you wish to enlarge a file system, you must make sure you can expand the size of the underlying partition first."
[^parted-mkpart]: Ubuntu 26.04.1 `parted(8)` — "mkpart [part-type name fs-type] start end ... part-type may be specified only with msdos and dvh partition tables ... name is required for GPT partition tables and fs-type is optional."
[^fstab-uuid]: Ubuntu 26.04.1 `fstab(5)` — "LABEL=<label> or UUID=<uuid> may be given instead of a device name. This is the recommended method, as device names are often a coincidence of hardware detection order, and can change when other disks are added or removed."
[^systemd-nofail]: Ubuntu 26.04.1 `systemd.mount(5)` — "With nofail, this mount will be only wanted, not required, by local-fs.target or remote-fs.target. ... This means that the boot will continue without waiting for the mount unit and regardless whether the mount point can be mounted successfully." `systemd.special(7)` — "emergency.target ... is also used when a file system check on a required file system fails and boot-up cannot continue."
[^fstab-gen]: Ubuntu 26.04.1 `systemd-fstab-generator(8)` — "systemd-fstab-generator is a generator that translates /etc/fstab (see fstab(5) for details) into native systemd units early at boot and when configuration of the system manager is reloaded." `systemctl(1)` — "daemon-reload: Reload the systemd manager configuration. This will rerun all generators ... and recreate the entire dependency tree."
