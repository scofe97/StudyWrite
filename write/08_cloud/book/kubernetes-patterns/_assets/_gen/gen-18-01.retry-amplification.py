# 타입 스펙: type-sequence
# 18-01 Spring App -> Ambassador Proxy -> External API 재시도 증폭(혼합 12x · 동종 9x/16x) 대 단일 계층 재시도
# 근거: Resilience4j Retry(maxAttempts=3 기본값, 최초 포함 총 3회), Envoy retry_policy(num_retries, 추가 재시도).
import sys; sys.path.insert(0, "."); sys.path.insert(0, "_gen")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO
import ddx

W, H = 960, 680

d = D(W, H, "KUBERNETES PATTERNS · 18-01",
      "이중 재시도 증폭과 단일 계층 위임 흐름",
      "Spring(Resilience4j maxAttempts=3)과 Envoy(num_retries=3) 재시도를 겹치면 외부 장애 시 요청이 3×(1+3)=12배(양층 동일 기준 시 9배 또는 16배)로 증폭되는 경로와, "
      "Envoy 한 층에만 num_retries=2(총 3회)를 두고 전체 예산을 앱 타임아웃보다 짧게 잡는 정상 경로를 ALT 프레임으로 비교하는 시퀀스 도식",
      lead="재시도는 한 층에만 두고, 프록시 재시도 합산 시간이 앱 타임아웃보다 짧아야 합니다")

# ── 액터 레인 3개 (한글 안전 ddx.lanes) ────────────────────────────────────
LX = ddx.lanes(d, [
    ("Spring App", "WebClient · Resilience4j"),
    ("Ambassador Proxy", "Envoy 등 · localhost"),
    ("External API", "원격 의존 서비스"),
], y0=96, lane_w=220)

# ── ALT 결합 프래그먼트 프레임 (2영역) ───────────────────────────────────────
FX, FY, FW, FH = 88, 168, 760, 436
DIV_Y = 392
d.o.append(f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" '
           f'fill="{INK}" fill-opacity="0.03" stroke="{RULE}" stroke-width="1.0"/>')
# Operator tab (eyebrow mono uppercase)
d.o.append(f'<rect x="{FX}" y="{FY}" width="44" height="18" rx="2" '
           f'fill="{PAPER}" stroke="{RULE}" stroke-width="1.0"/>')
d.t(FX + 22, FY + 13, "ALT", 8, MUTED, MONO, "middle", 600)

# 라이프라인 (프레임 안쪽)
for x in LX.values():
    d.line(x, d.lane_top + 4, x, FY + FH + 8, RULE, 1.0, "3 5")

# 활성화 막대 (narrow rect w=8)
def act(name, y0, y1, c=MUTED):
    x = LX[name]
    d.o.append(f'<rect x="{x - 4}" y="{y0}" width="8" height="{y1 - y0}" fill="{INK}" fill-opacity="0.06" stroke="{c}" stroke-width="0.9"/>')

act("Spring App", 224, 372, BAD)
act("Ambassador Proxy", 232, 364, BAD)
act("External API", 268, 332, BAD)

act("Spring App", 440, 592, OK)
act("Ambassador Proxy", 448, 584, OK)
act("External API", 484, 544, OK)

# ── 메시지 헬퍼 (한글 13px/12px KR, 선 겹침 회피) ────────────────────────────
def seq_msg(a, b, label, y, c, mk="ar", dash=None, sub=None, sw=1.5):
    x1, x2 = LX[a], LX[b]
    s = 1 if x2 > x1 else -1
    d.path(f"M {x1 + 8 * s} {y} L {x2 - 10 * s} {y}", c, sw, m=mk, dash=dash)
    mx = (x1 + x2) / 2
    d.t(mx, y - 10, label, 13, c, KR, "middle", 600)
    if sub:
        d.t(mx, y + 18, sub, 12, MUTED, KR, "middle")

# Region 1: 중첩 재시도 (BAD)
d.t(FX + 56, FY + 24, "[중첩: maxAttempts=3 × num_retries=3]", 13, BAD, KR, "start", 600)
seq_msg("Spring App", "Ambassador Proxy", "1 · 요청·재시도 (maxAttempts=3)", 236, BAD, "bad")
seq_msg("Ambassador Proxy", "External API", "2 · 시도당 4회 → 최대 12배 (3×4)", 272, BAD, "bad",
        sub="동종 기준: 양층 총 3회=9배 · 추가 3회=16배")
seq_msg("External API", "Ambassador Proxy", "3 · HTTP 503 오류 · 지연", 328, BAD, "bad", dash="5 4")
seq_msg("Ambassador Proxy", "Spring App", "4 · 타임아웃 · 부하 증폭", 364, BAD, "bad", dash="5 4")

# Region divider
d.line(FX + 8, DIV_Y, FX + FW - 8, DIV_Y, RULE, 1.0, "4 3")

# Region 2: 단일 계층 위임 (OK / headline ACC 1곳, 번호 1..4 리셋)
d.t(FX + 12, DIV_Y + 24, "[단일 계층 위임: Envoy만 재시도 · 앱 재시도 끔]", 13, OK, KR, "start", 600)
seq_msg("Spring App", "Ambassador Proxy", "1 · 단일 요청 (앱 재시도 off)", 448, INFO, "info")
seq_msg("Ambassador Proxy", "External API", "2 · Envoy num_retries=2 (총 3회)", 484, OK, "ok",
        sub="재시도 합산 시간 < 앱 타임아웃")
seq_msg("External API", "Ambassador Proxy", "3 · HTTP 200 OK (복구 응답)", 544, OK, "ok", dash="5 4")
seq_msg("Ambassador Proxy", "Spring App", "4 · 성공 반환 (최대 3배 제한)", 580, ACC, "acc", sw=1.7)

# ── 범례 ────────────────────────────────────────────────────────────────────
LEG_Y = 628
d.legend(LEG_Y, [
    ("중첩 재시도 증폭", BAD),
    ("단일 요청 전달", INFO),
    ("프록시 재시도 복구", OK),
    ("성공 반환 (핵심)", ACC),
])

d.save("18-01.retry-amplification.svg")
print("ok gen-18-01.retry-amplification")
