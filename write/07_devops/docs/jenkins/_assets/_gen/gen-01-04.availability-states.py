# 사실 출처: 01-04.정적·동적 Agent 와 Label.md 「2. 노드 Availability 세 가지」 87~121행
# 타입 스펙: type-state
"""01-04 Availability 세 정책의 60초 주기 온라인·오프라인 상태 전이와 가드 — 도식 생성기.

실행: cd ~/runners-high/write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-01-04.availability-states.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import (  # noqa: E402
    D,
    PAPER,
    INK,
    MUTED,
    SOFT,
    RULE,
    ACC,
    OK,
    WARN,
    BAD,
    INFO,
    KR,
    MONO,
)


def is_kr(s):
    return any("가" <= ch <= "힣" for ch in s)


class D2(D):
    """공용 dd.py 수정 없이 부제목·범례를 13px 한글로 렌더합니다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def band(self, x, y, w, h, name, sub, col):
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
            f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
        )
        self.t(x + 14, y + 22, name, 13, col, MONO, "start", 600)
        self.t(x + 98, y + 22, sub, 13, MUTED, KR if is_kr(sub) else MONO, "start", 400)

    def legend(self, y, items):
        self.line(12, y, self.w - 24, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 36 + tw


W, H = 960, 656
assert W % 4 == 0 and H % 4 == 0

d = D2(
    W,
    H,
    "JENKINS · RETENTION STRATEGY STATES",
    "Availability 세 정책의 상태 전이와 isLaunchSupported 가드",
    "ComputerRetentionWork 의 60초 주기 check() 루프에서 Always, Schedule, Demand 세 정책이 "
    "isLaunchSupported() 가드와 keepUpWhenActive, inDemandDelay, idleDelay 조건에 따라 "
    "노드를 온라인과 오프라인으로 전환하는 상태 전이도입니다.",
    lead="60초 주기 check() 가 각 정책의 가드를 평가하며, Demand 의 유휴 단절은 isLaunchSupported() 를 보지 않습니다",
)


def draw_state(x, y, w, h, title, sub, col, focal=False):
    cx = x + w // 2
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, w, h, ACC, 8, "20", 1.6)
        tc = ACC
    else:
        d.tone(x, y, w, h, col, 8, "14", 1.3)
        tc = col
    d.t(cx, y + 24, title, 14, tc, KR, "middle", 600)
    sf = KR if is_kr(sub) else MONO
    ss = 13 if sf == KR else 11.5
    d.t(cx, y + 44, sub, ss, MUTED, sf, "middle", 400)


# ── Band 1: Always (y=96..220) ───────────────────────────────────────────
B1_Y, B1_H = 96, 124
d.band(16, B1_Y, 928, B1_H, "Always", "상시 온라인 유지 · 자동 재연결", OK)

A_Y, A_H = 144, 56
A1_X, A1_W = 40, 184   # 40..224
A2_X, A2_W = 736, 188  # 736..924

# 전이: 오프라인 -> 온라인
d.arrow([(A1_X + A1_W, A_Y + 20), (A2_X - 2, A_Y + 20)], OK, "ok", 1.5)
d.t(480, A_Y + 8, "isLaunchSupported()=true · tryReconnect() (1~5회 → 12배수)", 13, OK, KR, "middle", 600)

# inbound 가드 표시 (재연결 미실행)
d.tone(304, A_Y + 34, 352, 28, BAD, 6, "12", 1.0)
d.t(480, A_Y + 53, "inbound (false): Controller 재연결 없음", 13, BAD, KR, "middle", 600)

draw_state(A1_X, A_Y, A1_W, A_H, "오프라인", "isOffline && !connecting", INFO)
draw_state(A2_X, A_Y, A2_W, A_H, "온라인", "빌드 수락 중", OK)

# ── Band 2: Schedule (y=232..428) ────────────────────────────────────────
B2_Y, B2_H = 232, 196
d.band(16, B2_Y, 928, B2_H, "Schedule", "startTimeSpec + upTimeMins · 기동·단절에 isLaunchSupported() 가드", INFO)

S_Y, S_H = 272, 56
S1_X, S1_W = 40, 144   # 40..184  (gap1: 184..416 = 232px)
S2_X, S2_W = 416, 136  # 416..552 (gap2: 552..736 = 184px)
S3_X, S3_W = 736, 188  # 736..924

# 1) 오프라인 -> 온라인 (예약 진입)
d.arrow([(S1_X + S1_W, S_Y + 18), (S2_X - 2, S_Y + 18)], OK, "ok", 1.5)
d.t(300, S_Y + 8, "예약 진입 · connect() [true]", 13, OK, KR, "middle", 600)

# 2) 온라인 -> 오프라인 (keepUpWhenActive=false 즉시 단절)
d.arrow([(S2_X, S_Y + 42), (S1_X + S1_W + 2, S_Y + 42)], BAD, "bad", 1.5)
d.t(300, S_Y + 59, "keepUp=false · 단절 [true]", 13, BAD, KR, "middle", 600)

# 3) 온라인 -> 드레인 (구간 종료 + keepUpWhenActive=true)
d.arrow([(S2_X + S2_W, S_Y + 28), (S3_X - 2, S_Y + 28)], WARN, "warn", 1.5)
d.t(644, S_Y + 16, "종료 · keepUp=true", 13, WARN, KR, "middle", 600)

# inbound 가드 안내 (연결 유지 · 배정만 차단)
d.tone(200, 346, 560, 28, WARN, 6, "12", 1.0)
d.t(480, 365, "isLaunchSupported()=false (inbound): 연결 유지 · 배정만 차단", 13, WARN, KR, "middle", 600)

# 4) 드레인 -> 오프라인 (하단 직각 복귀 레일)
S_RAIL_Y = 404
d.arrow(
    [(S3_X + S3_W // 2, S_Y + S_H), (S3_X + S3_W // 2, S_RAIL_Y), (S1_X + S1_W // 2, S_RAIL_Y), (S1_X + S1_W // 2, S_Y + S_H + 2)],
    WARN,
    "warn",
    1.4,
)
d.t(480, S_RAIL_Y - 8, "isIdle() → disconnect() [isLaunchSupported()=true]", 12, WARN, MONO, "middle", 600)

draw_state(S1_X, S_Y, S1_W, S_H, "오프라인", "예약 구간 외", INFO)
draw_state(S2_X, S_Y, S2_W, S_H, "온라인", "예약 구간 내", OK)
draw_state(S3_X, S_Y, S3_W, S_H, "드레인 유예", "isAcceptingTasks()=false", WARN)

# ── Band 3: Demand (y=440..600) ──────────────────────────────────────────
B3_Y, B3_H = 440, 160
d.band(16, B3_Y, 928, B3_H, "Demand", "inDemandDelay 기동 · idleDelay 단절", ACC)

D_Y, D_H = 480, 60
D1_X, D1_W = 40, 248   # 40..288
D2_X, D2_W = 736, 188  # 736..924

# 1) 오프라인 -> 온라인 (수요 기동)
d.arrow([(D1_X + D1_W, D_Y + 16), (D2_X - 2, D_Y + 16)], OK, "ok", 1.5)
d.t(512, D_Y + 6, "isLaunchSupported()=true · 큐 대기 > inDemandDelay", 13, OK, KR, "middle", 600)

# 2) 온라인 -> 오프라인 (유휴 단절 — focal ACC)
d.arrow([(D2_X, D_Y + 46), (D1_X + D1_W + 2, D_Y + 46)], ACC, "acc", 1.7)
d.t(512, D_Y + 66, "유휴 > idleDelay 단절 · isLaunchSupported() 미검사", 13, ACC, KR, "middle", 600)

# inbound 단절 후 동작 안내
d.tone(140, 562, 680, 28, ACC, 6, "12", 1.0)
d.t(480, 581, "inbound: Controller 재기동 불가 · 재접속 반복, -noReconnect 면 오프라인", 13, ACC, KR, "middle", 600)

draw_state(D1_X, D_Y, D1_W, D_H, "오프라인", "inbound 는 재기동 불가", ACC, focal=True)
draw_state(D2_X, D_Y, D2_W, D_H, "온라인", "작업 실행 · 유휴 감시", OK)

# ── 범례 ─────────────────────────────────────────────────────────────────
LEG_Y = 612
d.legend(
    LEG_Y,
    [
        ("온라인 · 기동", OK),
        ("오프라인 대기", INFO),
        ("드레인 유예", WARN),
        ("즉시 단절 · 미지원", BAD),
        ("inbound 단절·재접속 주의", ACC),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "01-04.availability-states.svg"
d.save(str(out_path))
print("saved", out_path)
