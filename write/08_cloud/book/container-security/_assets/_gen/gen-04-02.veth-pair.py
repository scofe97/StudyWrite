# 타입 스펙: type-architecture — 두 network namespace(컨테이너 PID 28586 · 기본 PID 1)를 zone 으로 묶고, 라우팅 테이블 조회 → ve1(192.168.1.100/24) → ve2 패킷 전달 흐름과 1~4단계 연결 순서를 상하로 대조한다. focal 은 veth 쌍 패킷 전달 경로.
# 사실 출처: 노트 §1(lo 초기 기본값 DOWN 시작, ip link add ve1 netns 28586 type veth peer name ve2 netns 1, 양 끝 UP·한쪽 DOWN이면 링크 DOWN, ip addr add 192.168.1.100/24 dev ve1, 컨테이너·호스트 격리 라우팅 테이블 192.168.1.0/24, ve2 외부 통신은 추가 설정)
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 920, 592


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


d = D(
    W, H, "ARCHITECTURE · 04-02 §1",
    "veth 쌍을 양 끝 UP 하고 IP 를 붙여야 패킷이 라우팅을 거쳐 전달됩니다",
    "컨테이너 network namespace(PID 28586)는 초기 기본값인 DOWN 상태의 lo 하나로 시작한다. "
    "1 쌍 생성(ip link add ve1 netns 28586 type veth peer name ve2 netns 1)으로 ve1·ve2 를 꽂고, "
    "2 양 끝 UP(ip link set ve1/ve2 up, 한쪽 DOWN이면 링크 DOWN), 3 IP 부여(ip addr add 192.168.1.100/24 dev ve1), "
    "4 경로·송신 순서로 구성하면 컨테이너 격리 라우팅 테이블(192.168.1.0/24)을 조회한 패킷이 ve1 에서 기본 namespace(PID 1)의 ve2 로 전달된다.",
    lead="위는 패킷이 라우팅 테이블을 거쳐 ve1 → ve2 로 건너가는 구조, 아래는 1~4 연결 순서입니다.",
)

# ── 상단 zone 2개 (y=96..328) ─────────────────────────────────────────────
ZY, ZH, ZW = 96, 232, 400
LX, RX = 20, 500
for x, name, sub in (
    (LX, "컨테이너 network namespace", "PID 28586"),
    (RX, "기본 network namespace", "PID 1"),
):
    d.box(x, ZY, ZW, ZH, "#ffffff06", RULE, 1.0, 8)
    fit(name, 14, 240)
    d.t(x + 16, ZY + 28, name, 14, INK, KR, "start", 600)
    d.t(x + ZW - 16, ZY + 28, sub, 12, MUTED, MONO, "end")

R1, R2, NH = 140, 248, 64

# ── 상단 연결선·화살표 (상자보다 먼저 그려 z-order 유지) ──────────────────
# veth 패킷 전달 화살표: ve1(404) → ve2(516), span 106px
CY1 = R1 + NH // 2  # 172
d.arrow([(406, CY1), (512, CY1)], ACC, "acc", 2.0)
fit("veth 쌍", 13, 76)
d.t(460, CY1 - 12, "veth 쌍", 13, ACC, KR, "middle", 600)
fit("패킷 전달", 12, 76)
d.t(460, CY1 + 22, "패킷 전달", 12, MUTED, KR, "middle")

# 컨테이너 라우팅 테이블 → ve1 조회 화살표 (span 38px; 38*4=152 > 106)
d.arrow([(292, R2 - 2), (292, R1 + NH + 4)], INFO, "info", 1.5)
d.t(304, (R1 + NH + R2) // 2 + 4, "4 경로 조회", 12, INFO, KR, "start", 600)

# 라우팅 격리 표기 (중앙 빈 공간 x=420..500)
d.t(460, R2 + NH // 2 + 4, "테이블 격리", 12, MUTED, KR, "middle", 600)


def node(x, y, w, title, sub, c=None, tf=MONO, sub_size=13):
    fit(title, 14, w - 16)
    fit(sub, sub_size, w - 16)
    if c:
        d.tone(x, y, w, NH, c, 6, "14", 1.2)
    else:
        d.box(x, y, w, NH)
    d.t(x + w / 2, y + 26, title, 14, c or INK, tf, "middle", 600)
    d.t(x + w / 2, y + 50, sub, sub_size, MUTED, kr(sub), "middle")


# 좌측 컨테이너 노드
node(36, R1, 136, "lo", "초기 기본값 · DOWN", BAD, MONO, sub_size=12)
node(184, R1, 220, "ve1 (UP)", "192.168.1.100/24", OK)
node(36, R2, 368, "컨테이너 라우팅 테이블", "192.168.1.0/24 → dev ve1", INFO, KR)

# 우측 기본 namespace 노드
node(516, R1, 368, "ve2 (UP)", "호스트 쪽 끝 · 외부는 추가 설정", OK)
node(516, R2, 368, "호스트 라우팅 테이블", "컨테이너 테이블과 별개", None, KR)

# ── 하단 1~4단계 연결 순서 (y=344..516) ───────────────────────────────────
d.t(20, 358, "시작: 컨테이너 외부 통신 요청 — veth 연결 4단계", 13, MUTED, KR, "start", 600)
BY, BH, BW, GAP = 372, 144, 196, 32
STEPS = [
    ("1 쌍 생성", ["ip link add ve1", "netns 28586 type veth", "peer name ve2 netns 1"], BAD, "생성 직후 DOWN"),
    ("2 양 끝 UP", ["ip link set ve1/ve2 up", "한쪽 DOWN이면 링크 DOWN"], OK, "링크 계층 개통"),
    ("3 IP 부여", ["ip addr add", "192.168.1.100/24 dev ve1"], INFO, "직결 경로 자동 추가"),
    ("4 경로·송신", ["192.168.1.0/24 조회", "ve1 → ve2 전달"], ACC, "직결만 가능(외부 별도)"),
]
for k, (title, lines, c, res) in enumerate(STEPS):
    x = 20 + k * (BW + GAP)
    if k:
        # span 28px (28*4=112 > 106)
        d.arrow([(x - GAP + 1, BY + BH // 2), (x - 3, BY + BH // 2)], SOFT, "soft", 1.3)
    d.box(x, BY, BW, BH)
    fit(title, 14, BW - 16)
    d.t(x + 14, BY + 26, title, 14, INK, KR, "start", 600)
    y0 = BY + 52 if len(lines) == 3 else BY + 58
    dy = 20 if len(lines) == 3 else 24
    for n, ln in enumerate(lines):
        fit(ln, 12, BW - 16)
        d.t(x + BW / 2, y0 + n * dy, ln, 12, INFO if k != 0 else MUTED, kr(ln), "middle")
    fit(res, 12, BW - 16)
    d.t(x + BW / 2, BY + BH - 16, res, 12, c, KR, "middle", 600)

d.legend(544, [("DOWN·차단", BAD), ("UP·개통", OK), ("IP·라우팅", INFO), ("veth 전달 (핵심)", ACC)])
d.save(str(ASSETS / "04-02.veth-pair.svg"))
print("ok 04-02 veth-pair")
