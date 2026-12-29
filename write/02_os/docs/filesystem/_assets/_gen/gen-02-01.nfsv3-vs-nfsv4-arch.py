#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture — 클라이언트 호스트, 방화벽 경계, NFS 서버 호스트(유저공간·커널·로컬 파일시스템) 3개 실행 구획에서 상단 NFSv3 다중 보조 포트(rpcbind 111·동적 MOUNT/NLM/NSM·2049)와 하단 NFSv4/v4.1 단일 TCP 2049·fsid=0 가상 루트·커널 [nfsd] 직접 I/O를 대조하는 아키텍처 도식. focal 은 NFSv4 TCP 2049 단일 관문 1곳.
"""NFSv3 다중 보조 포트 대 NFSv4 단일 포트·커널 nfsd 구조 도식 생성기.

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
            self.t(cx, mid + 4, sub, 13 if sf1 == KR else 11, MUTED, sf1, "middle", 400)
            self.t(cx, mid + 24, sub2, 13 if sf2 == KR else 11, MUTED, sf2, "middle", 400)
        elif sub:
            self.t(cx, y + h // 2 - 4, title, tsz, tc, tf, "middle", 600)
            sf = KR if _has_kr(sub) else MONO
            self.t(cx, y + h // 2 + 16, sub, 13 if sf == KR else 11, MUTED, sf, "middle", 400)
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
W, H = 960, 620
assert W % 4 == 0 and H % 4 == 0

d = Arch13(
    W,
    H,
    "ARCHITECTURE · 02-01 §1",
    "NFSv3 다중 보조 포트와 NFSv4 단일 상태 트리",
    "클라이언트 호스트, 방화벽 경계, nfs-kernel-server 서버 호스트의 실행 구획을 나누어, 상단 NFSv3 경로(rpcbind 111·동적 MOUNT/NLM/NSM·2049)와 하단 NFSv4/v4.1 경로(단일 TCP 2049·fsid=0 가상 루트·커널 [nfsd] 직접 I/O)를 대조하는 아키텍처 도식.",
    lead="시작: 클라이언트 마운트·I/O 요청이 방화벽과 서버 유저공간·커널 스레드를 지나는 경로 대조",
)

# ── 1. 실행 계층 구획 (z-order: zones → arrows → nodes) ────────────────────
# Zone 1: Client Host (x=16..244, y=96..552)
d.zone_in(16, 96, 228, 456, "CLIENT HOST")
# Zone 2: Firewall Boundary (x=284..468, y=96..552)
d.zone_in(284, 96, 184, 456, "방화벽 경계")
# Zone 3: NFS Server Host (x=508..944, y=96..552)
d.zone_in(508, 96, 436, 456, "NFS SERVER (nfsd)")

# 상단(Track A: NFSv3) / 하단(Track B: NFSv4/v4.1) 트랙 구분선 (stroke-width 0.9로 범례선 0.8과 분리)
DIV_Y = 332
d.line(20, DIV_Y, W - 20, DIV_Y, RULE, 0.9, dash="6 4")

# 서버 내부 유저공간 / 커널공간 라벨
d.t(616, 136, "유저공간 (인가)", 13, MUTED, KR, "middle", 500)
d.t(832, 136, "커널 (데이터 I/O)", 13, MUTED, KR, "middle", 500)
d.line(724, 144, 724, 536, RULE, 0.9, dash="3 4")

# 트랙 식별 라벨 (클라이언트 영역 상단)
d.t(32, 136, "A · NFSv3 (다중 포트)", 13, WARN, KR, "start", 700)
d.t(32, 356, "B · NFSv4/v4.1", 13, OK, KR, "start", 700)

# ── 2. 직각 연결 화살표 (nodes 보다 먼저 그려 z-order 확보, 교차 0건) ───────
# Track A (NFSv3): A1 (111), A2 (동적 포트), A3 (2049)
# A1: Client mount.nfs (y=180) -> FW 111 -> Server User rpcbind·mountd
d.arrow([(228, 180), (298, 180)], WARN, m="warn", sw=1.5)
d.t(264, 168, "A1", 11, WARN, MONO, "middle", 700)
d.arrow([(452, 180), (522, 180)], WARN, m="warn", sw=1.5)

# A2: Client rpc.statd (y=240) -> FW 동적 포트 -> Server User rpc.statd (NSM 은 statd 끼리 통신)
d.arrow([(228, 240), (298, 240)], BAD, m="bad", sw=1.5)
d.t(264, 228, "A2", 11, BAD, MONO, "middle", 700)
d.arrow([(452, 240), (522, 240)], BAD, m="bad", sw=1.5)

# A3: Client Kernel NFSv3 (y=292) -> FW TCP 2049 -> Server Kernel [nfsd]·lockd (y=292)
d.arrow([(228, 292), (298, 292)], INFO, m="info", sw=1.5)
d.t(264, 280, "A3", 11, INFO, MONO, "middle", 700)
d.arrow([(452, 292), (742, 292)], INFO, m="info", sw=1.5)

# Track B (NFSv4/v4.1):
# B1 (FOCAL ACC): Client NFSv4 (y=416) -> FW TCP 2049 단일 -> Server Kernel [nfsd] (y=416)
d.arrow([(228, 416), (298, 416)], ACC, m="acc", sw=1.6)
d.t(264, 404, "B1", 11, ACC, MONO, "middle", 700)
# FW (452, 416) -> up-and-over Server User? No! Place Server User at y=476, Server Kernel at y=384..456 so B1 runs straight!
d.arrow([(452, 416), (742, 416)], ACC, m="acc", sw=1.6)
d.t(616, 404, "복합 RPC · 세션 · 리스", 13, ACC, KR, "middle", 600)

# B2 (INFO dashed): Server User exportfs·rpc.mountd (y=496) -> Server Kernel [nfsd] (y=444)
d.arrow([(708, 496), (724, 496), (724, 444), (742, 444)], INFO, m="info", sw=1.4, dash="4 3")
d.t(616, 456, "B2 etab 인가 주입", 13, INFO, KR, "middle", 600)

# B3 (OK): Server Kernel [nfsd] (x=836, y=456) -> 로컬 XFS·ext4 (x=836, y=482)
d.arrow([(836, 456), (836, 480)], OK, m="ok", sw=1.5)
d.t(880, 474, "B3 직접 I/O", 13, OK, KR, "middle", 600)

# Track A Kernel [nfsd]·lockd -> 로컬 XFS·ext4? Connect Track A Kernel right-edge down? Or keep Track A self-contained with sublabel.
# Actually clean vertical dashed from Track A [nfsd] (y=316) down to Track B [nfsd] is confusing; better to note 로컬 FS 접근 inside Track A kernel card.

# ── 3. 컴포넌트 노드 배치 ──────────────────────────────────────────────────
# Track A — Client (x=32..228, w=196)
d.node(32, 152, 196, 56, "mount.nfs", "유저공간 마운트", c=WARN)
d.node(32, 216, 196, 48, "rpc.statd (NSM)", "잠금 복구 통지", c=BAD)
d.node(32, 272, 196, 40, "커널 NFSv3 · lockd", c=INFO)

# Track A — Firewall ports (x=300..452, w=152)
d.node(300, 152, 152, 56, "111 · 동적 포트", "rpcbind · MOUNT", c=WARN)
d.node(300, 216, 152, 48, "동적 포트", "NSM", c=BAD)
d.node(300, 272, 152, 40, "2049 · NLM 동적", c=INFO)

# Track A — Server User (x=524..708, w=184) & Server Kernel (x=744..928, w=184)
d.node(524, 152, 184, 56, "rpcbind · rpc.mountd", "포트 안내 · MOUNT 인가", c=WARN)
d.node(524, 216, 184, 48, "rpc.statd (NSM)", "잠금 상태 복구", c=BAD)
d.node(744, 272, 184, 40, "[nfsd] · lockd", c=INFO)
d.t(616, 284, "데이터 · NLM 잠금", 13, INFO, KR, "middle", 600)

# Track B — Client (x=32..228, w=196)
d.node(32, 376, 196, 80, "커널 VFS · NFSv4", "mount.nfs · nfsidmap", c=OK, sub2="단일 세션 상태 유지")
d.box(32, 472, 196, 60, PAPER2, RULE, 0.9, 6)
d.t(130, 496, "rpcbind 미사용", 13, INK, KR, "middle", 600)
d.t(130, 518, "1포트 방화벽", 13, MUTED, KR, "middle", 400)

# Track B — Firewall FOCAL (x=300..452, w=152, h=80)
d.node(300, 376, 152, 80, "TCP 2049 단일", "fsid=0 가상 루트", c=ACC, focal=True, sub2="방화벽 1포트")

# Track B — Server User (x=524..708, y=472..536) & Server Kernel (x=744..928, y=376..456) & Local FS (x=744..928, y=484..536)
d.node(524, 472, 184, 64, "exportfs · rpc.mountd", "/var/lib/nfs/etab", c=INFO, sub2="커널 인가 캐시 갱신")
d.node(744, 376, 184, 80, "[nfsd] 커널 스레드", "fsid=0 · 복합 RPC", c=OK, sub2="내장 리스 잠금")
d.node(744, 484, 184, 52, "로컬 XFS · ext4", "/srv/nfs 백엔드", c=OK)

# ── 4. 범례 (하단 여유 24px >= 16px) ───────────────────────────────────────
LEG_Y = 572
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("NFSv3 포트 조회", WARN),
        ("동적 포트 부담", BAD),
        ("제어 · 공통 경로", INFO),
        ("NFSv4 단일 2049 (강조)", ACC),
        ("커널 I/O · 통합 트리", OK),
    ],
)

out = d.save("02-01.nfsv3-vs-nfsv4-arch.svg")
print("saved:", out)
