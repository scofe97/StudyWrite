# 타입 스펙: type-sequence
# 13-01 환경변수 기동 순서 의존 실패 vs CoreDNS 순서 무관 성공 대조 시퀀스
# 원서 근거: Ch13 Ex 13-2(p.5-6) RANDOM_GENERATOR_SERVICE_HOST=10.109.72.32, PORT=80.
# 시각 정정: ALT 분기 제목 배경 마스크로 Pod A 세로 점선 관통 겹침 제거, CoreDNS watch·kubelet 주입 주체 정밀화.
import sys; sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 716

d = D(W, H, "KUBERNETES PATTERNS · 13-01",
      "환경변수 기동 순서 함정과 CoreDNS 조회 대조",
      "Pod A가 random-generator Service보다 먼저 기동해 RANDOM_GENERATOR_SERVICE_HOST 환경변수가 "
      "영구 누락되는 실패 시퀀스와, Service 생성 후 순서와 무관하게 CoreDNS가 ClusterIP(10.109.72.32)를 반환하는 "
      "성공 시퀀스를 ALT 결합 프래그먼트로 대조한 시퀀스 다이어그램",
      lead="환경변수는 execve 시점에 고정되어 소급 주입이 불가하며, CoreDNS는 Service 생성 후 모든 Pod에 응답합니다")

# ── 4개 참여자 레인 (모두 4의 배수, 한글 13px) ────────────────────────────────
LANES = [
    ("Pod A (먼저 기동)", "Service 생성 전"),
    ("CoreDNS", "kube-system DNS"),
    ("Kubernetes API", "Service 생성"),
    ("Pod B (나중 기동)", "Service 생성 후"),
]
LANE_W = 188
Y_LANE = 100
LANE_H = 52
CENTERS = [120, 360, 600, 840]
LX = {nm: cx for (nm, _), cx in zip(LANES, CENTERS)}

Y_TOP = Y_LANE + LANE_H      # 152
Y_RAIL_BOT = 640

# ── Z-Order 1: Lifelines + ALT Combined Fragment ────────────────────────────
for cx in CENTERS:
    d.line(cx, Y_TOP + 4, cx, Y_RAIL_BOT, RULE, 1.0, "4 5")

ALT_X, ALT_Y, ALT_W, ALT_H = 24, 384, 912, 236
ALT_DIV_Y = 488
d.o.append(f'<rect x="{ALT_X}" y="{ALT_Y}" width="{ALT_W}" height="{ALT_H}" rx="4" '
           f'fill="{INK}" fill-opacity="0.025" stroke="{RULE}" stroke-width="1.0"/>')
d.o.append(f'<rect x="{ALT_X}" y="{ALT_Y}" width="44" height="18" rx="2" '
           f'fill="{PAPER}" stroke="{RULE}" stroke-width="1.0"/>')
d.t(ALT_X + 22, ALT_Y + 13, "ALT", 9, MUTED, MONO, "middle", 600)

# 불투명 배경 박스로 세로 점선 라이프라인 관통 겹침 제거
def guard_label(x, y, txt, c, w):
    d.o.append(f'<rect x="{x - 4}" y="{y - 15}" width="{w}" height="21" rx="2" fill="{PAPER}"/>')
    d.t(x, y, txt, 13, c, KR, "start", 600)

guard_label(ALT_X + 56, ALT_Y + 16, "[환경변수 방식 — 기동 순서 의존]", BAD, 240)
d.line(ALT_X + 8, ALT_DIV_Y, ALT_X + ALT_W - 8, ALT_DIV_Y, RULE, 1.0, "5 4")
guard_label(ALT_X + 16, ALT_DIV_Y + 24, "[CoreDNS 방식 — Service 생성 후 무관]", ACC, 268)

def is_ascii(s): return all(ord(c) < 128 or c in '·:/-=' for c in s)

def seq_msg(a, b, label, y, c, mk="ar", dash=None, sub=None, sub2=None):
    x1, x2 = LX[a], LX[b]
    s = 1 if x2 > x1 else -1
    d.path(f"M {x1 + 10 * s} {y} L {x2 - 12 * s} {y}", c, 1.6, m=mk, dash=dash)
    mx = (x1 + x2) // 2
    d.t(mx, y - 10, label, 13, c, MONO if is_ascii(label) else KR, "middle", 600)
    if sub:
        d.t(mx, y + 16, sub, 11 if is_ascii(sub) else 13, MUTED,
            MONO if is_ascii(sub) else KR, "middle")
    if sub2:
        d.t(mx, y + 30, sub2, 11 if is_ascii(sub2) else 13, MUTED,
            MONO if is_ascii(sub2) else KR, "middle")

def state_chip(a, txt, y, c, w=180, sub=None):
    cx = LX[a]
    h = 48 if sub else 32
    d.tone(cx - w // 2, y - h // 2, w, h, c, 5, "14", 1.2)
    if sub:
        d.t(cx, y - 4, txt, 13, c, KR, "middle", 600)
        d.t(cx, y + 16, sub, 11 if is_ascii(sub) else 13, MUTED,
            MONO if is_ascii(sub) else KR, "middle")
    else:
        d.t(cx, y + 5, txt, 13, c, KR, "middle", 600)

# ── Z-Order 2: 참여자 헤더 박스 ─────────────────────────────────────────────
for (nm, sub), cx in zip(LANES, CENTERS):
    d.box(cx - LANE_W // 2, Y_LANE, LANE_W, LANE_H, PAPER2, RULE, 1.0, 6)
    d.t(cx, Y_LANE + 22, nm, 13, INK, KR, "middle", 600)
    d.t(cx, Y_LANE + 41, sub, 11 if is_ascii(sub) else 13, MUTED,
        MONO if is_ascii(sub) else KR, "middle")

# ── Z-Order 3: 공통 기동 타임라인 (y=192..352) ──────────────────────────────
state_chip("Pod A (먼저 기동)", "1 시작: Pod A 기동", 192, WARN, w=184, sub="execve · Service 없음")
state_chip("Kubernetes API", "2 Service 생성", 228, INFO, w=176, sub="10.109.72.32:80")

seq_msg("Kubernetes API", "CoreDNS", "3 watch · A 레코드", 280, INFO, mk="info", dash="5 4",
        sub="random-generator.default.", sub2="svc.cluster.local")
seq_msg("Kubernetes API", "Pod B (나중 기동)", "4 kubelet 주입", 336, OK, mk="ok",
        sub="HOST · PORT 환경변수")

# ── ALT 영역 1: 환경변수 방식 (y=408..472) ──────────────────────────────────
state_chip("Pod A (먼저 기동)", "5a 변수 영구 누락", 440, BAD, w=184, sub="재기동 전까지 불가")
state_chip("Pod B (나중 기동)", "5b 변수 조회 성공", 440, OK, w=184, sub="10.109.72.32:80 획득")

# ── ALT 영역 2: CoreDNS 방식 (y=520..616) ───────────────────────────────────
seq_msg("Pod A (먼저 기동)", "CoreDNS", "6 DNS 질의", 540, INFO, mk="info",
        sub="random-generator")
seq_msg("CoreDNS", "Pod A (먼저 기동)", "7 10.109.72.32 반환", 592, ACC, mk="acc", dash="5 4",
        sub="Service 생성 후 즉시 성공")

# ── 범례 ───────────────────────────────────────────────────────────────────
LEG_Y = Y_RAIL_BOT + 20      # 660
d.legend(LEG_Y, [
    ("선기동 주의", WARN),
    ("API · DNS watch", INFO),
    ("변수 누락", BAD),
    ("정상 주입", OK),
    ("DNS 성공", ACC),
])

d.save("13-01.env-var-timing.svg")
print("ok gen-13-01.env-var-timing")
