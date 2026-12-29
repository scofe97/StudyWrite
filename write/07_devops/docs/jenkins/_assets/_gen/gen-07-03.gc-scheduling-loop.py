# 타입 스펙: type-loop
# 4절 GC 정지가 스케줄링 정지인 이유 — 단일 JVM 공유 허브와 6단계 GC→maintain() 중단→큐 적체→힙 압박 되먹임 고리
import math, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 920, 620
d = D(W, H, "JENKINS · GC FEEDBACK LOOP",
      "GC 정지가 스케줄링 정지로 번지는 되먹임",
      "큐 아이템 증가와 JVM 힙 압박이 Stop-the-World Full GC 를 유발하고 maintain() 중단으로 큐가 더 쌓이는 순환 구조",
      lead="단일 JVM 에서 STW Full GC 가 길어지면 maintain() 이 멈추고, 쌓인 큐가 다시 힙을 압박함")

# ── 1. 파라미터 기반 원형 기하 산출 (type-loop §2) ────────────────────────
CX, CY = 460.0, 324.0
R = 196.0
SW, SH = 200.0, 56.0
HW, HH = 196.0, 68.0
MARKER_OVERHANG = 1.6
SPOKE_GAP = 7.0

stations = [
    ("1 큐 아이템 급증", "queue.size ↑ · 상태 누적", INFO, False),
    ("2 JVM 힙 압박", "heap.usage → 1.0 근접", WARN, False),
    ("3 STW Full GC 정지", "모든 앱 스레드 중단", ACC, True),
    ("4 maintain() 중단", "5초 주기 · 락 점유 정지", BAD, False),
    ("5 빈 Executor 유휴", "배정 정지 · UI 무응답", BAD, False),
    ("6 큐 추가 적체", "buildable ↑ · 힙 압박 가중", WARN, False),
]
N = len(stations)


def round4(v):
    return round(v / 4.0) * 4.0


def box_ray_dist(ux, uy, half_w, half_h):
    dx = half_w / abs(ux) if abs(ux) > 1e-9 else float("inf")
    dy = half_h / abs(uy) if abs(uy) > 1e-9 else float("inf")
    return min(dx, dy)


def circle_rect_intersections(bx, by, bw, bh, cx, cy, r):
    pts = []
    # 수직 변 x = bx, bx + bw
    for xe in (bx, bx + bw):
        rem = r * r - (xe - cx) ** 2
        if rem >= 0:
            dy = math.sqrt(rem)
            for ye in (cy - dy, cy + dy):
                if by - 1e-6 <= ye <= by + bh + 1e-6:
                    pts.append((xe, ye))
    # 수평 변 y = by, by + bh
    for ye in (by, by + bh):
        rem = r * r - (ye - cy) ** 2
        if rem >= 0:
            dx = math.sqrt(rem)
            for xe in (cx - dx, cx + dx):
                if bx - 1e-6 <= xe <= bx + bw + 1e-6:
                    pts.append((xe, ye))
    # 중복 제거
    uniq = []
    for p in pts:
        if all(math.hypot(p[0] - q[0], p[1] - q[1]) > 0.5 for q in uniq):
            uniq.append(p)
    return uniq


def norm_angle_diff(a, b):
    return (a - b + math.pi) % (2 * math.pi) - math.pi


# 스테이션 중심·사각형 좌표 산출
geom = []
for k in range(N):
    theta = math.radians(-90.0 + k * (360.0 / N))
    ux, uy = math.cos(theta), math.sin(theta)
    px = CX + R * ux
    py = CY + R * uy
    bx = round4(px - SW / 2.0)
    by = round4(py - SH / 2.0)
    # 원-사각형 교점 2개를 시계방향 entry / exit 로 분류
    inter = circle_rect_intersections(bx, by, SW, SH, CX, CY, R)
    classified = []
    for ix, iy in inter:
        phi = math.atan2(iy - CY, ix - CX)
        classified.append((norm_angle_diff(phi, theta), ix, iy, phi))
    classified.sort(key=lambda t: t[0])
    q_entry = (classified[0][1], classified[0][2], classified[0][3])
    q_exit = (classified[-1][1], classified[-1][2], classified[-1][3])
    geom.append((theta, ux, uy, px, py, bx, by, q_entry, q_exit))


# ── 2. 시계방향 원형 링 화살표 (A R R 0 0 1, z-order 상 박스보다 먼저) ───
for k in range(N):
    nxt = (k + 1) % N
    q_exit = geom[k][8]
    q_entry_nxt = geom[nxt][7]
    phi_end = q_entry_nxt[2] - MARKER_OVERHANG / R
    ex = CX + R * math.cos(phi_end)
    ey = CY + R * math.sin(phi_end)
    # focal(k=2) 전후는 ACC, 정지/적체 구간은 BAD/WARN, 기본은 MUTED
    col = ACC if k == 2 else (BAD if k in (3, 4) else (WARN if k in (1, 5) else MUTED))
    mk = "acc" if col == ACC else ("bad" if col == BAD else ("warn" if col == WARN else "ar"))
    path_d = f"M {q_exit[0]:.3f} {q_exit[1]:.3f} A {R:.1f} {R:.1f} 0 0 1 {ex:.3f} {ey:.3f}"
    d.path(path_d, c=col, sw=1.5 if col == ACC else 1.3, m=mk)


# ── 3. 중심 허브로 향하는 방사형 점선 스포크 (type-loop §2.3) ────────────
for k in range(N):
    _, ux, uy, px, py, _, _, _, _ = geom[k]
    d_st = box_ray_dist(ux, uy, SW / 2.0, SH / 2.0)
    d_hb = box_ray_dist(ux, uy, HW / 2.0, HH / 2.0)
    sx = px - d_st * ux
    sy = py - d_st * uy
    ex = CX + (d_hb + SPOKE_GAP) * ux
    ey = CY + (d_hb + SPOKE_GAP) * uy
    d.arrow([(round(sx, 2), round(sy, 2)), (round(ex, 2), round(ey, 2))],
            c=SOFT, m="soft", sw=1.0, dash="5 4")


# ── 4. 스테이션 6개 박스 ─────────────────────────────────────────────────
for k, (title, sub, col, is_focal) in enumerate(stations):
    _, _, _, _, _, bx, by, _, _ = geom[k]
    cx = bx + SW / 2.0
    if is_focal:
        d.tone(int(bx), int(by), int(SW), int(SH), c=ACC, r=6, op="18", sw=1.6)
        tfg = ACC
    else:
        d.box(int(bx), int(by), int(SW), int(SH), fill=PAPER2, stroke=col, sw=1.1, r=6)
        tfg = INK
    d.t(cx, by + 23, title, 13, tfg, KR, "middle", 600)
    d.t(cx, by + 43, sub, 12, MUTED, KR, "middle")


# ── 5. 중앙 공유 상태 허브 (type-loop §3·§5: 다크 모드 반전 허브) ─────────
hx, hy = int(CX - HW / 2), int(CY - HH / 2)
d.box(hx, hy, int(HW), int(HH), fill=INK, stroke=INK, sw=1.2, r=8)
d.t(CX, CY - 4, "Controller 단일 JVM", 13, PAPER, KR, "middle", 600)
d.t(CX, CY + 16, "힙 · ReentrantLock 공유", 12, PAPER, KR, "middle")


# ── 6. 범례 ────────────────────────────────────────────────────────────
d.legend(576, [
    ("핵심 전환 (STW Full GC)", ACC),
    ("초기 유입", INFO),
    ("힙 압박·큐 적체", WARN),
    ("스케줄링·배정 정지", BAD),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "07-03.gc-scheduling-loop.svg")
d.save(out_path)
print("ok 07-03.gc-scheduling-loop.svg")
