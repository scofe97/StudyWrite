# 타입 스펙: type-process
# 26-01 API 요청 하나가 통과하는 세 관문 (원서 Fig 26-1 확장)
# 본문: HTTP 요청이 kube-apiserver의 1. 인증(OR 결합·순서 미고정) -> 2. 인가(모듈 순차 첫 결정·RBAC만 허용 합집합)
#   -> 3. 어드미션(Mutating -> 스키마 검증 -> Validating AND 순차 통과) -> 최종 처리(etcd 저장·응답)를 지나는 규칙과
#   읽기(GET) 우회(3단계·etcd 쓰기 생략), 각 단계 거부 결과(401 · 403 · 400·403·422)를 비교한다.
import sys
sys.path.insert(0, ".")
sys.path.insert(0, "_gen")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO
import ddx

W, H = 960, 536

d = D(
    W,
    H,
    "KUBERNETES PATTERNS · 26-01",
    "API 요청이 통과하는 세 관문과 판정 규칙",
    "클라이언트 API 요청이 kube-apiserver 내부의 인증(OR 결합), 인가(모듈 순차 첫 결정·RBAC만 허용 합집합), "
    "어드미션(AND 순차 통과) 세 관문을 거쳐 쓰기 반영(etcd 저장) 또는 읽기 응답(어드미션·저장 생략)으로 갈리는 흐름과 단계별 실패 코드를 보입니다.",
    lead="인증은 하나만 성공(OR), 인가는 모듈 순차 첫 결정(RBAC만 허용 합집합), 어드미션은 전원 통과(AND)입니다",
)

# ── kube-apiserver 경계 존 (z-order: zone → arrows → nodes) ──────────────────
ZX, ZY, ZW, ZH = 176, 96, 768, 368
d.box(ZX, ZY, ZW, ZH, PAPER2, RULE, 1.0, 8)
d.t(ZX + 16, ZY + 22, "kube-apiserver 요청 처리 파이프라인", 13, MUTED, KR, "start", 600)

# ── 직각 화살표 (노드보다 먼저 그린다) ────────────────────────────────────────
CY = 232
# 시작 → 1. 인증
d.arrow([(148, CY), (194, CY)], INFO, "info", 1.5)
d.t(171, CY - 12, "1", 12, INFO, MONO, "middle", 600)

# 1. 인증 → 2. 인가
d.arrow([(360, CY), (390, CY)], INFO, "info", 1.5)
d.t(375, CY - 12, "2", 12, INFO, MONO, "middle", 600)

# 2. 인가 → 3. 어드미션
d.arrow([(560, CY), (590, CY)], ACC, "acc", 1.5)
d.t(575, CY - 12, "3", 12, ACC, MONO, "middle", 600)

# 3. 어드미션 → 쓰기 반영 (etcd 저장)
d.arrow([(764, CY), (794, CY)], OK, "ok", 1.5)
d.t(779, CY - 12, "4", 12, OK, MONO, "middle", 600)

# 읽기(GET·LIST·WATCH) 우회 점선 화살표: 2. 인가 상단 → 우측 거터 → 읽기 응답 카드 직행 (쓰기 저장 미경유)
d.arrow([(476, 160), (476, 136), (932, 136), (932, 392), (918, 392)], OK, "ok", 1.4, dash="5 4")
d.t(704, 128, "GET·LIST·WATCH · 3단계·쓰기 생략", 13, OK, KR, "middle", 600)

# 각 관문 하단 거부 분기 (수직 화살표 + 오른쪽 start 정렬 라벨)
for cx, lab in ((276, "1a 전원 실패"), (476, "2a 거부·무의견"), (676, "3a 1건 거부")):
    d.arrow([(cx, 304), (cx, 358)], BAD, "bad", 1.4, dash="4 3")
    d.t(cx + 10, 336, lab, 13, BAD, KR, "start", 600)

# ── 시작 노드 (외부 클라이언트) ───────────────────────────────────────────────
d.o.append(
    f'<rect x="24" y="{CY - 44}" width="124" height="88" rx="12" '
    f'fill="{INFO}12" stroke="{INFO}" stroke-width="1.2"/>'
)
d.t(86, CY - 16, ddx.fit("시작: API 요청", 13, 112, "start"), 13, INFO, KR, "middle", 600)
d.t(86, CY + 8, ddx.fit("kubectl · Pod SA", 11, 112, "client"), 11, INK, MONO, "middle")
d.t(86, CY + 28, ddx.fit("HTTPS REST", 11, 112, "proto"), 11, MUTED, MONO, "middle")


# ── 단계 카드 헬퍼 ────────────────────────────────────────────────────────────
def stage_card(x, w, head, rule, sub1, sub2, mech, c, focal=False):
    y, h = 160, 144
    cx = x + w // 2
    if focal:
        d.tone(x, y, w, h, ACC, 6, "14", 1.5)
        hc, s1c = ACC, ACC
    else:
        d.tone(x, y, w, h, c, 6, "10", 1.1)
        hc, s1c = c, c
    d.t(cx, y + 24, ddx.fit(head, 13, w - 12, head), 13, hc, KR, "middle", 600)
    d.line(x + 12, y + 36, x + w - 12, y + 36, RULE, 0.8)
    d.t(cx, y + 60, ddx.fit(rule, 14, w - 12, rule), 14, INK, KR, "middle", 600)
    d.t(cx, y + 84, ddx.fit(sub1, 13, w - 12, sub1), 13, s1c, KR, "middle")
    d.t(cx, y + 106, ddx.fit(sub2, 13, w - 12, sub2), 13, MUTED, KR, "middle")
    fam = MONO if all(ord(ch) < 128 or ch in "· " for ch in mech) else KR
    msz = 11 if fam == MONO else 13
    d.t(cx, y + 130, ddx.fit(mech, msz, w - 12, mech), msz, SOFT, fam, "middle")


stage_card(
    196, 164,
    "1. 인증 (AuthN)",
    "OR 결합",
    "1개 성공 시 통과",
    "평가 순서 미고정",
    "X.509 · JWT · OIDC",
    INFO,
)
stage_card(
    392, 168,
    "2. 인가 (AuthZ)",
    "모듈 순차 첫 결정",
    "Allow·Deny 단락",
    "RBAC만 허용 합집합",
    "Node · RBAC · Webhook",
    ACC,
    focal=True,
)
stage_card(
    592, 172,
    "3. 어드미션",
    "AND 전원 통과",
    "Mutating → 스키마",
    "→ Validating 검증",
    "Webhook · Policy",
    WARN,
)

# 4단계 상단: 쓰기 반영 카드 (3. 어드미션 → etcd 저장)
FX, FY, FW, FH = 796, 160, 120, 144
FCX = FX + FW // 2
d.tone(FX, FY, FW, FH, OK, 6, "10", 1.2)
d.t(FCX, FY + 24, "쓰기 반영", 13, OK, KR, "middle", 600)
d.line(FX + 12, FY + 36, FX + FW - 12, FY + 36, RULE, 0.8)
d.t(FCX, FY + 62, "etcd 저장", 14, INK, KR, "middle", 600)
d.t(FCX, FY + 88, ddx.fit("create·update", 11, FW - 12, "w1"), 11, OK, MONO, "middle")
d.t(FCX, FY + 108, ddx.fit("delete·connect", 11, FW - 12, "w2"), 11, OK, MONO, "middle")
d.t(FCX, FY + 130, ddx.fit("API 응답 반환", 12, FW - 12, "w3"), 12, MUTED, KR, "middle")


# ── 하단 거부 결과 카드 ──────────────────────────────────────────────────────
def reject_card(x, w, code, desc, mono_code=True):
    y, h = 360, 80
    cx = x + w // 2
    d.tone(x, y, w, h, BAD, 6, "10", 1.1)
    d.t(cx, y + 32, ddx.fit(code, 12 if mono_code else 13, w - 12, code),
        12 if mono_code else 13, BAD, MONO if mono_code else KR, "middle", 600)
    d.t(cx, y + 58, ddx.fit(desc, 13, w - 12, desc), 13, MUTED, KR, "middle")


reject_card(196, 164, "401 Unauthorized", "인증 실패 종료", mono_code=True)
reject_card(392, 168, "403 Forbidden", "명시 거부·기본 거부", mono_code=True)
reject_card(592, 172, "400 · 403 · 422", "정책·스키마 위반", mono_code=True)

# 4단계 하단: 읽기 응답 카드 (2. 인가 우회 → 직접 응답, etcd 저장 미경유)
d.tone(796, 344, 120, 96, OK, 6, "0C", 1.1)
d.t(FCX, 366, "읽기 응답", 13, OK, KR, "middle", 600)
d.t(FCX, 390, ddx.fit("etcd 조회·반환", 12, FW - 12, "r1"), 12, INK, KR, "middle", 600)
d.t(FCX, 412, ddx.fit("GET·LIST·WATCH", 11, FW - 12, "r2"), 11, OK, MONO, "middle")
d.t(FCX, 430, ddx.fit("3단계·쓰기 생략", 12, FW - 12, "r3"), 12, MUTED, KR, "middle")

# ── 범례 ─────────────────────────────────────────────────────────────────────
LEG_Y = 488
d.legend(
    LEG_Y,
    [
        ("인증 OR", INFO),
        ("인가 (AuthZ)", ACC),
        ("어드미션 AND", WARN),
        ("최종·GET 우회", OK),
        ("거부 종료", BAD),
    ],
)

d.save("26-01.access-control-rbac.svg")
print("ok gen-26-01.access-control-rbac", W, H)
