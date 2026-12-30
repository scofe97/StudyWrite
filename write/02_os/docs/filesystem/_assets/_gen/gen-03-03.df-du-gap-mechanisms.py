#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture — 유저 공간(도구·FD), VFS(dentry·마운트·statfs 중계), 파일시스템(superblock·블록) 3개 실행 구획에서 df(statfs superblock 집계)와 du(살아 있는 dentry 트리 순회)가 A 열린 삭제 파일(NLINK=0·4GiB 미반환, 단일 focal), B 마운트 가림(하위 10GiB 은닉·mount --bind 확인), C ext4 예약 블록(100GiB 기준 5%+resv_clusters 차감·Avail=0·Use%=100%) 세 조건에서 갈라지는 아키텍처 도식.
"""df(statfs)와 du가 어긋나는 세 구조 아키텍처 생성기.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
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

    def node(self, x, y, w, h, title, sub=None, c=INFO, focal=False):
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
        if sub:
            sf = KR if _has_kr(sub) else MONO
            self.t(cx, y + h // 2 - 4, title, tsz, tc, tf, "middle", 600)
            self.t(cx, y + h // 2 + 15, sub, 13 if sf == KR else 11, INK if focal else MUTED, sf, "middle", 400)
        else:
            self.t(cx, y + h // 2 + 5, title, tsz, tc, tf, "middle", 600)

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
W, H = 960, 716
assert W % 4 == 0 and H % 4 == 0

d = Arch13(
    W,
    H,
    "ARCHITECTURE · 03-03 §3",
    "df(statfs)와 du가 어긋나는 세 구조",
    "유저 공간(프로세스 FD·df·du·lsof -nP +L1), VFS(dentry·마운트·statfs 중계), 파일시스템(superblock·블록) 세 구획에서 A unlink 후 열린 FD(NLINK=0·4GiB 미반환), B 마운트 가림(신규 마운트가 원본 10GiB 은닉·mount --bind 확인), C ext4 예약 블록(100GiB 중 5%+resv_clusters 차감·Avail=0·Use%=100%) 세 조건이 모두 VFS 를 거쳐 갈리는 아키텍처 도식.",
    lead="시작: du(dentry 조회)와 df(statfs 조회)가 VFS 를 거쳐 볼륨을 읽을 때 세 조건에서 갈립니다",
)

# ── 1. 실행 계층 구획 (z-order: zones → dividers → arrows → nodes) ─────────
# 3 flat zones (y=96..648, h=552); 구획 간격 96px -> 화살표 110px 통일, 라벨 좌우 여유 ≥12px
d.zone_in(16, 96, 240, 552, "유저 공간 · 도구 · FD")
d.zone_in(352, 96, 248, 552, "VFS · dentry · 마운트")
d.zone_in(696, 96, 248, 552, "FS superblock · 블록")

# 트랙 구분선 (stroke-width 0.9로 범례선 0.8과 분리)
d.line(20, 304, W - 20, 304, RULE, 0.9, dash="6 4")
d.line(20, 484, W - 20, 484, RULE, 0.9, dash="6 4")

# 트랙 식별 라벨
d.t(24, 144, "A · 열린 삭제 FD (4GiB)", 13, ACC, KR, "start", 700)
d.t(24, 328, "B · 마운트 가림 (10GiB)", 13, WARN, KR, "start", 700)
d.t(24, 508, "C · ext4 예약 (100GiB)", 13, BAD, KR, "start", 700)

# ── 2. 직각 연결 화살표 (모두 110px 수평, 교차 0건, VFS 경유) ────────────────
# Track A (upper y=186, lower y=254)
d.arrow([(248, 186), (358, 186)], INFO, m="info", sw=1.5)
d.t(304, 176, "A1 조회", 13, INFO, KR, "middle", 600)

d.arrow([(248, 254), (358, 254)], ACC, m="acc", sw=1.6)
d.t(304, 244, "A2 statfs", 12, ACC, MONO, "middle", 700)

d.arrow([(592, 254), (702, 254)], ACC, m="acc", sw=1.6)
d.t(648, 244, "A2 집계", 13, ACC, KR, "middle", 600)

# Track B (upper y=370, lower y=438)
d.arrow([(248, 370), (358, 370)], INFO, m="info", sw=1.5)
d.t(304, 360, "B1 조회", 13, INFO, KR, "middle", 600)

d.arrow([(248, 438), (358, 438)], OK, m="ok", sw=1.5)
d.t(304, 428, "B2 --bind", 12, OK, MONO, "middle", 700)

d.arrow([(592, 438), (702, 438)], OK, m="ok", sw=1.5)
d.t(648, 428, "B2 실점유", 13, OK, KR, "middle", 600)

# Track C (upper y=546, lower y=606)
d.arrow([(248, 546), (358, 546)], INFO, m="info", sw=1.5)
d.t(304, 536, "C1 조회", 13, INFO, KR, "middle", 600)

d.arrow([(248, 606), (358, 606)], BAD, m="bad", sw=1.5)
d.t(304, 596, "C2 statfs", 12, BAD, MONO, "middle", 700)

d.arrow([(592, 606), (702, 606)], BAD, m="bad", sw=1.5)
d.t(648, 596, "C2 차감", 13, BAD, KR, "middle", 600)

# ── 3. 컴포넌트 노드 배치 (좌 x=24 w=224, 중 x=360 w=232, 우 x=704 w=232) ──
# Track A: upper y=160..212, lower y=228..280
d.node(24, 160, 224, 52, "du -xh /var/log", "대상 0B", c=INFO)
d.node(360, 160, 232, 52, "dentry 제거(unlink)", "NLINK=0 · 트리 소실", c=WARN)

d.node(24, 228, 224, 52, "앱 fd/3 · df -h", "lsof -nP +L1", c=ACC)
d.node(360, 228, 232, 52, "FD → inode 참조", "statfs(2) 중계", c=ACC)
d.node(704, 228, 232, 52, "inode · 블록 4GiB", "f_bfree 미반환 · +4GiB", c=ACC, focal=True)

# Track B: upper y=344..396, lower y=412..464
d.node(24, 344, 224, 52, "du -xh /data", "신규 마운트 · 대상 0B", c=INFO)
d.node(360, 344, 232, 52, "신규 마운트 덮음", "원본 10GiB 은닉", c=WARN)

d.node(24, 412, 224, 52, "df -h · mount --bind", "Used +10GiB · 원본 노출", c=OK)
d.node(360, 412, 232, 52, "비재귀 원본 /data", "바인드 뷰 · 원본 조회", c=OK)
d.node(704, 412, 232, 52, "원본 FS 블록 10GiB", "하위 파일 유지", c=INFO)

# Track C: upper y=524..568, lower y=580..632
d.node(24, 524, 224, 44, "du 합계 95GiB", c=INFO)
d.node(360, 524, 232, 44, "dentry 95GiB", c=INFO)

d.node(24, 580, 224, 52, "df -h · uid=1000", "Avail=0 · 95/(95+0)=100%", c=BAD)
d.node(360, 580, 232, 52, "ext4_statfs() 전달", "f_bavail 차감", c=BAD)
d.node(704, 580, 232, 52, "5GiB + resv_clusters", "100−95−5=0 · ≤16MiB", c=BAD)

# ── 4. 범례 (하단 여유 24px >= 16px) ───────────────────────────────────────
LEG_Y = 668
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("du 순회 · FS 블록", INFO),
        ("dentry 제거 · 가림", WARN),
        ("열린 FD 미반환 (강조)", ACC),
        ("--bind 노출 경로", OK),
        ("예약 차감 · 거부", BAD),
    ],
)

out = d.save("03-03.df-du-gap-mechanisms.svg")
print("saved:", out)
