# 타입 스펙: type-deployment
# 07-01 §4 멀티 노드 동시 빌드 환경에서 캐시 PVC 접근 모드(RWO · RWX · 공유 RO + 로컬 emptyDir) 토폴로지 비교
# 값 출처: Kubernetes Persistent Volumes Access Modes 문서, Gradle Dependency Caching (GRADLE_RO_DEP_CACHE)
"""07-01 §4 빌드 캐시 접근 모드 토폴로지 비교 — 도식 생성기.

실행: cd ~/runners-high/write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-01.cache-access-modes.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, KR, MONO

W, H = 960, 540
d = D(
    W,
    H,
    "JENKINS · 07-01 §4 · CACHE ACCESS MODES",
    "멀티 노드 동시 빌드와 캐시 PVC 접근 모드",
    "Node A 와 Node B 에 흩어진 동시 빌드 Pod 가 RWO 단일 PVC, RWX 공유 쓰기, 공유 읽기 전용 PVC 와 Pod 로컬 emptyDir 분리 구조에서 각각 어떻게 동작하는지 비교하는 배치 도식",
    lead="RWO 는 타 노드 마운트가 막히고 RWX 는 동시 쓰기가 충돌하므로, 공유 읽기 전용(RO)과 Pod 로컬 쓰기 분리가 안전합니다",
)


def est_tw(label, size=13):
    return sum(size * (1.0 if "가" <= ch <= "힣" else 0.62) for ch in str(label)) + 16


def col_zone(x, y, w, h, label, c=MUTED, stroke=None):
    st = stroke or f"{INK}33"
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{st}" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    tw = est_tw(label, 13)
    d.o.append(f'<rect x="{x + 12}" y="{y - 10}" width="{tw:.0f}" height="20" fill="{PAPER}"/>')
    d.t(x + 20, y + 4, label, 13, c, KR, "start", 600)


def stop_x(cx, cy, c=BAD):
    d.line(cx - 10, cy, cx + 10, cy, c, 2.0)
    d.line(cx - 6, cy - 6, cx + 6, cy + 6, c, 1.8)
    d.line(cx + 6, cy - 6, cx - 6, cy + 6, c, 1.8)


COL_W, GAP = 296, 12
XS = [24, 24 + COL_W + GAP, 24 + (COL_W + GAP) * 2]  # 24, 332, 640
ZY, ZH = 112, 320
NODE_Y, NODE_H, NODE_W = 144, 88, 128
PVC_Y, PVC_H, PVC_W = 328, 88, 268

# ── 1. 3개 패턴 열 존 ────────────────────────────────────────────────────────
col_zone(XS[0], ZY, COL_W, ZH, "1. RWO 단일 PVC", MUTED)
col_zone(XS[1], ZY, COL_W, ZH, "2. RWX 공유 쓰기", MUTED)
col_zone(XS[2], ZY, COL_W, ZH, "3. 공유 RO + 로컬 분리", ACC, stroke=ACC)

# ── 2. 열 1: RWO 단일 PVC ────────────────────────────────────────────────────
x0 = XS[0]
n1x, n2x = x0 + 14, x0 + 154
c1, c2 = n1x + NODE_W // 2, n2x + NODE_W // 2

d.arrow([(c1, NODE_Y + NODE_H), (c1, PVC_Y - 2)], OK, "ok", 1.6)
d.t(c1 + 12, 286, "RW 마운트", 13, OK, KR, "start", 600)

d.path(f"M {c2} {NODE_Y + NODE_H} L {c2} 288", BAD, 1.6, dash="4 3")
stop_x(c2, 294, BAD)
d.t(c2 + 16, 286, "차단", 13, BAD, KR, "start", 600)

d.box(n1x, NODE_Y, NODE_W, NODE_H, PAPER2, OK, 1.0, 6)
d.t(n1x + 10, NODE_Y + 18, "NODE A", 8, OK, MONO, "start", 600)
d.t(c1, NODE_Y + 46, "Pod #1", 13, INK, MONO, weight=600)
d.t(c1, NODE_Y + 68, "빌드 실행", 13, OK, KR)

d.box(n2x, NODE_Y, NODE_W, NODE_H, PAPER2, BAD, 1.0, 6)
d.t(n2x + 10, NODE_Y + 18, "NODE B", 8, BAD, MONO, "start", 600)
d.t(c2, NODE_Y + 46, "Pod #2", 13, INK, MONO, weight=600)
d.t(c2, NODE_Y + 68, "Pending 대기", 13, BAD, KR)

d.box(x0 + 14, PVC_Y, PVC_W, PVC_H, PAPER2, BAD, 1.1, 6)
d.t(x0 + 24, PVC_Y + 18, "PVC · RWO", 8, BAD, MONO, "start", 600)
d.t(x0 + 148, PVC_Y + 40, "ReadWriteOnce", 13, INK, MONO, weight=600)
d.t(x0 + 148, PVC_Y + 60, "단일 노드만 RW 허용", 13, MUTED, KR)
d.t(x0 + 148, PVC_Y + 78, "타 노드 Pod 기동 불가", 13, BAD, KR)

# ── 3. 열 2: RWX 공유 쓰기 ───────────────────────────────────────────────────
x1 = XS[1]
n1x, n2x = x1 + 14, x1 + 154
c1, c2 = n1x + NODE_W // 2, n2x + NODE_W // 2

d.arrow([(c1, NODE_Y + NODE_H), (c1, PVC_Y - 2)], WARN, "warn", 1.6)
d.t(c1 + 12, 286, "RW 쓰기", 13, WARN, KR, "start", 600)

d.arrow([(c2, NODE_Y + NODE_H), (c2, PVC_Y - 2)], WARN, "warn", 1.6)
d.t(c2 + 12, 286, "RW 쓰기", 13, WARN, KR, "start", 600)

d.box(n1x, NODE_Y, NODE_W, NODE_H, PAPER2, WARN, 1.0, 6)
d.t(n1x + 10, NODE_Y + 18, "NODE A", 8, WARN, MONO, "start", 600)
d.t(c1, NODE_Y + 46, "Pod #1", 13, INK, MONO, weight=600)
d.t(c1, NODE_Y + 68, "동시 기록", 13, WARN, KR)

d.box(n2x, NODE_Y, NODE_W, NODE_H, PAPER2, WARN, 1.0, 6)
d.t(n2x + 10, NODE_Y + 18, "NODE B", 8, WARN, MONO, "start", 600)
d.t(c2, NODE_Y + 46, "Pod #2", 13, INK, MONO, weight=600)
d.t(c2, NODE_Y + 68, "동시 기록", 13, WARN, KR)

d.box(x1 + 14, PVC_Y, PVC_W, PVC_H, PAPER2, WARN, 1.1, 6)
d.t(x1 + 24, PVC_Y + 18, "PVC · RWX", 8, WARN, MONO, "start", 600)
d.t(x1 + 148, PVC_Y + 40, "ReadWriteMany", 13, INK, MONO, weight=600)
d.t(x1 + 148, PVC_Y + 60, "다중 노드 동시 RW 마운트", 13, MUTED, KR)
d.t(x1 + 148, PVC_Y + 78, "락 경합 · 캐시 손상 위험", 13, WARN, KR)

# ── 4. 열 3: 공유 RO + 로컬 emptyDir 분리 (Focal) ────────────────────────────
x2 = XS[2]
n1x, n2x = x2 + 14, x2 + 154
c1, c2 = n1x + NODE_W // 2, n2x + NODE_W // 2

d.arrow([(c1, NODE_Y + NODE_H), (c1, PVC_Y - 2)], OK, "ok", 1.6)
d.t(c1 + 12, 286, "RO 읽기", 13, OK, KR, "start", 600)

d.arrow([(c2, NODE_Y + NODE_H), (c2, PVC_Y - 2)], OK, "ok", 1.6)
d.t(c2 + 12, 286, "RO 읽기", 13, OK, KR, "start", 600)

for nx, cx, nd, pd in ((n1x, c1, "NODE A", "Pod #1"), (n2x, c2, "NODE B", "Pod #2")):
    d.box(nx, NODE_Y, NODE_W, NODE_H, PAPER2, OK, 1.0, 6)
    d.t(nx + 10, NODE_Y + 18, nd, 8, OK, MONO, "start", 600)
    d.t(cx, NODE_Y + 42, pd, 13, INK, MONO, weight=600)
    d.box(nx + 10, NODE_Y + 52, NODE_W - 20, 26, PAPER, RULE, 0.8, 4)
    d.t(cx, NODE_Y + 69, "emptyDir (RW)", 11, OK, MONO)

d.tone(x2 + 14, PVC_Y, PVC_W, PVC_H, ACC, r=6, op="14", sw=1.4)
d.t(x2 + 24, PVC_Y + 18, "PVC · ROX / RWX", 8, ACC, MONO, "start", 600)
d.t(x2 + 148, PVC_Y + 40, "ROX/RWX · readOnly: true", 12, ACC, MONO, weight=600)
d.t(x2 + 148, PVC_Y + 60, "GRADLE_RO_DEP_CACHE", 11, INK, MONO)
d.t(x2 + 148, PVC_Y + 78, "신규 캐시 → Pod 로컬 분리", 13, OK, KR)

# ── 5. RWOP 보조 안내 & Legend ───────────────────────────────────────────────
d.t(24, 460, "참고: ReadWriteOncePod(RWOP) · 클러스터 전체 단일 Pod 배타 RW", 13, MUTED, KR, "start")

d.legend(
    488,
    [
        ("안전 마운트 (RW/RO)", OK),
        ("동시 쓰기 충돌 위험", WARN),
        ("타 노드 마운트 차단", BAD),
        ("권장 분리 패턴", ACC),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "07-01.cache-access-modes.svg"
d.save(str(out_path))
print("saved", out_path)
