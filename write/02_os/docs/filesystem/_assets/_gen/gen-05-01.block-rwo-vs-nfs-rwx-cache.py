#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture — 워커 노드 커널, 접근 경계·프로토콜, 공유 디스크·NFS 서버 3개 실행 구획에서 상단 블록 로컬 FS(ext4) 다중 노드 마운트(A1~A4: 노드 A↔B 무효화 채널 부재와 독립 직접 블록 I/O로 RW+RW 파손 및 RW+RO stale·EUCLEAN, 하단 단서로 모든 노드 읽기 전용(ro, ROX)일 때만 예외 안전함을 명시)와 하단 NFSv4 다중 노드 RWX(B1~B4: close→open 순서 표지, TCP 2049 RPC·OPEN/change cto 재검증·NFS 서버 [nfsd] 다중 스레드의 단일 커널 캐시·저널 중재 및 로컬 VFS 위임, 단일 focal)를 대조하는 아키텍처 도식.
"""블록 로컬 FS(RWO) 대 NFS([nfsd] 단일 캐시 중재 RWX) 아키텍처 도식 생성기.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc


def _has_kr(text):
    return any("가" <= ch <= "힣" for ch in str(text))


def _tw(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


class Arch13(D):
    """한글 13px 가독성과 내부 존 헤더 규약을 지키는 Architecture 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def zone_in(self, x, y, w, h, label, c=MUTED):
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
            f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
        )
        kr = _has_kr(label)
        self.t(x + 16, y + 22, label, 13 if kr else 12, c, KR if kr else MONO, "start", 600)

    def node(self, x, y, w, h, title, sub=None, c=INFO, focal=False, sub2=None):
        self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
        if focal:
            self.tone(x, y, w, h, ACC, r=6, op="18", sw=1.6)
            tc = ACC
        else:
            self.tone(x, y, w, h, c, r=6, op="12", sw=1.1)
            tc = INK
        cx = x + w // 2
        tf = KR if _has_kr(title) else MONO
        tsz = 13 if tf == KR else 12
        if sub and sub2:
            mid = y + h // 2
            self.t(cx, mid - 18, title, tsz, tc, tf, "middle", 600)
            sf1 = KR if _has_kr(sub) else MONO
            sf2 = KR if _has_kr(sub2) else MONO
            self.t(cx, mid + 4, sub, 13 if sf1 == KR else 11, INK if focal else MUTED, sf1, "middle", 400)
            self.t(cx, mid + 24, sub2, 13 if sf2 == KR else 11, MUTED, sf2, "middle", 400)
        elif sub:
            self.t(cx, y + h // 2 - 4, title, tsz, tc, tf, "middle", 600)
            sf = KR if _has_kr(sub) else MONO
            self.t(cx, y + h // 2 + 16, sub, 13 if sf == KR else 11, INK if focal else MUTED, sf, "middle", 400)
        else:
            self.t(cx, y + h // 2 + 4, title, tsz, tc, tf, "middle", 600)

    def legend(self, y, items):
        self.line(12, y, self.w - 20, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 84
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
            x += 34 + int(_tw(lab, 13))


# ── 파라미터 격자 (모든 좌표·간격은 4의 배수) ──────────────────────────────
W, H = 960, 692
assert W % 4 == 0 and H % 4 == 0

d = Arch13(
    W,
    H,
    "ARCHITECTURE · 05-01 §4",
    "블록 로컬 FS(RWO) 대 NFS([nfsd] 중재 RWX)",
    "워커 노드 커널, 접근 경계·프로토콜, 공유 디스크·NFS 서버 세 구획에서 상단 블록 로컬 FS(ext4) 다중 노드 마운트 실패(A1~A4: 노드 A↔B 무효화 채널 부재와 독립 직접 블록 I/O로 RW+RW 파손 및 RW+RO stale·EUCLEAN, 하단 단서로 모든 노드 읽기 전용(ro, ROX)일 때만 예외 안전함을 명시)와 하단 NFSv4 다중 노드 RWX 성립(B1~B4: close→open 순서, TCP 2049 RPC·OPEN/change cto 재검증·NFS 서버 [nfsd] 다중 스레드의 단일 inode/address_space 및 로컬 VFS 위임 중재)을 대조하는 아키텍처 도식.",
    lead="시작: 두 워커 노드가 같은 볼륨의 파일을 동시에 읽고 쓸 때 캐시·저널 소유권이 갈립니다",
)

# ── 1. 실행 계층 구획 (3 flat zones, z-order: zones → dividers → arrows → nodes)
d.zone_in(16, 96, 312, 528, "워커 노드 A · B 커널")
d.zone_in(372, 96, 224, 528, "접근 경계 · 프로토콜")
d.zone_in(640, 96, 304, 528, "공유 디스크 · NFS 서버")

# 상하 트랙 구분선 (stroke-width 0.9로 범례선 0.8과 분리)
DIV_Y = 372
d.line(20, DIV_Y, W - 20, DIV_Y, RULE, 0.9, dash="6 4")

# 트랙 식별 라벨
d.t(28, 136, "A · 블록 ext4 다중 마운트 (RWO)", 13, BAD, KR, "start", 700)
d.o.append(f'<rect x="28" y="336" width="288" height="28" rx="6" fill="{PAPER}"/>')
d.tone(28, 336, 288, 28, OK, r=6, op="12", sw=1.0)
d.t(172, 354, "ROX(안전): 모든 노드 ro,noload·블록 RO", 13, OK, KR, "middle", 600)
d.t(28, 396, "B · NFSv4 다중 마운트 (RWX)", 13, OK, KR, "start", 700)

# ── 2. 직교 연결 화살표 (nodes 보다 먼저 배치, 교차 0건) ───────────────────
# Track A:
# 노드 A↔B 사이 끊어진 점선 (무효화 채널 부재 표시, 경로 중간이 아닌 노드 간 경계)
d.line(84, 220, 84, 256, WARN, 1.4, dash="3 3")
d.t(100, 242, "X 무효화 채널 없음", 13, WARN, KR, "start", 600)

# A1: Node A (316, 184) -> Direct Block Write (382, 184)
d.arrow([(316, 184), (382, 184)], BAD, m="bad", sw=1.6)
d.t(348, 172, "A1", 11, BAD, MONO, "middle", 700)

# A2: Direct Block Write (584, 184) -> Shared Disk /dev/sdb1 (650, 184)
d.arrow([(584, 184), (650, 184)], BAD, m="bad", sw=1.6)
d.t(616, 172, "A2", 11, BAD, MONO, "middle", 700)

# A3: Node B (316, 292) -> Direct Block I/O (382, 292)
d.arrow([(316, 292), (382, 292)], WARN, m="warn", sw=1.6)
d.t(348, 280, "A3", 11, WARN, MONO, "middle", 700)

# A4: Direct Block I/O (584, 292) -> Shared Disk /dev/sdb1 (650, 292) (수평 직선)
d.arrow([(584, 292), (650, 292)], WARN, m="warn", sw=1.6)
d.t(616, 280, "A4", 11, WARN, MONO, "middle", 700)

# Track B:
# B1: Node A (316, 448) -> (348, 448) -> (348, 480) -> TCP 2049 (382, 480)
d.arrow([(316, 448), (348, 448), (348, 480), (382, 480)], INFO, m="info", sw=1.6)
d.t(348, 436, "B1", 11, INFO, MONO, "middle", 700)

# B2: Node B (316, 544) -> (348, 544) -> (348, 512) -> TCP 2049 (382, 512)
d.arrow([(316, 544), (348, 544), (348, 512), (382, 512)], INFO, m="info", sw=1.6)
d.t(348, 560, "B2", 11, INFO, MONO, "middle", 700)

# B3: TCP 2049 (584, 480) -> NFS Server [nfsd] (650, 480) (수평 직선)
d.arrow([(584, 480), (650, 480)], ACC, m="acc", sw=1.6)
d.t(616, 468, "B3", 11, ACC, MONO, "middle", 700)

# B4: NFS Server [nfsd] (792, 504) -> Local ext4 (792, 542) (수직 직선)
d.arrow([(792, 504), (792, 542)], OK, m="ok", sw=1.6)
d.t(804, 528, "B4 로컬 VFS 위임", 13, OK, KR, "start", 600)

# ── 3. 컴포넌트 노드 배치 ──────────────────────────────────────────────────
# Track A — Worker Nodes (x=28..316, w=288)
d.node(28, 148, 288, 72, "노드 A 커널 (RW)", "folio index=1 수정", c=BAD, sub2="독립 비트맵 · blk #512")
d.node(28, 256, 288, 72, "노드 B 커널 (RW / RO)", "독립 구버전 캐시", c=WARN, sub2="RW 중복 · RO stale/EUCLEAN")

# Track A — Boundary (x=384..584, w=200)
d.node(384, 148, 200, 72, "직접 블록 쓰기", "jbd2 · blk #512", c=BAD)
d.node(384, 256, 200, 72, "직접 블록 I/O", "무효화 없이 디스크 접근", c=WARN)

# Track A — Shared Block Disk (x=652..932, w=280, h=180; A2·A4 수평 직결)
d.node(652, 148, 280, 180, "/dev/sdb1 (ext4)", "RW+RW 저널·블록 파손", c=BAD, sub2="RW+RO 구버전 판독 (stale)")

# Track B — Worker Nodes (x=28..316, w=288, 두 클라이언트 INFO 색 통일)
d.node(28, 412, 288, 72, "노드 A NFS 클라이언트", "1) close(2) flush (쓰기 시)", c=INFO, sub2="dirty 페이지 서버 전송")
d.node(28, 508, 288, 72, "노드 B NFS 클라이언트", "2) open(2) OPEN/change 검증", c=INFO, sub2="변경 시 캐시 무효화 (cto)")

# Track B — Boundary (x=384..584, w=200)
d.node(384, 452, 200, 88, "TCP 2049 · NFSv4", "블록 직접 접근 차단", c=INFO, sub2="RPC 파일 연산 위임")

# Track B — NFS Server Kernel FOCAL (x=652..932, w=280)
d.node(652, 412, 280, 92, "NFS 서버 [nfsd] (다중 스레드)", "정본 inode · address_space", c=ACC, focal=True, sub2="단일 커널 캐시·저널 중재")
d.node(652, 544, 280, 64, "서버 로컬 디스크 (ext4)", "단일 커널만 저널·블록 소유", c=OK)

# ── 4. 범례 (하단 여유 24px >= 16px) ───────────────────────────────────────
LEG_Y = 644
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("이중 할당·파손", BAD),
        ("무효화 부재·stale", WARN),
        ("NFS 클라이언트·RPC", INFO),
        ("[nfsd] 단일 중재", ACC),
        ("안전 경계 (ROX·RWX)", OK),
    ],
)

out = d.save("05-01.block-rwo-vs-nfs-rwx-cache.svg")
print("saved:", out)
