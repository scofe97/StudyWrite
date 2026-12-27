# 타입 스펙: type-tree — 루트(Dockerfile 공격 표면 축소) 아래 세 갈래(코드 축소 · 권한 축소 · 변조·노출 차단)로 Dockerfile 권고 아홉 항목을 묶는다. focal 은 RUN 편집 권한 제한.
# 사실 출처: 노트 §2 Dockerfile 보안 모범 사례(최소 베이스·멀티스테이지·불필요 코드 제외 / 비root 숫자 UID·setuid 제외·민감 마운트 회피 / RUN 편집 제한·비밀 층 제외·필수 패키지 빌드 포함)
# Layout conventions: W=920, H=548, 루트 w=256 중앙 · 버스 y=168 · 묶음 w=280 x=20·320·620 · 잎 w=244 h=60 stride=76, 척추 x=묶음 x+20, 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, INK, MUTED, SOFT, ACC, INFO, KR, MONO, RULE

W, H = 920, 548
GX = [20, 320, 620]
GW = 280
LW, LH, LSTRIDE = 244, 60, 76
LY0 = 256


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


class D12(D):
    """dd.py 공용 파일을 수정하지 않고 lead·범례 한글만 12px(폭 920의 1.3%)로 맞춘다."""
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            x += 40 + int(sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab))
        assert x <= s.w - 16, f"legend overflow: {x}"


d = D12(
    W, H, "TREE · 06-02 §2 DOCKERFILE",
    "Dockerfile 권고 아홉 항목은 모두 공격 표면을 줄입니다",
    "Dockerfile 공격 표면 축소 아래 코드 축소, 권한 축소, 변조·노출 차단 세 갈래로 본문과 1:1 대응하는 아홉 권고가 걸려 있다. "
    "가장 날카로운 경고는 RUN 편집 권한 제한(빌드 머신 임의 명령 실행 위험)이다.",
    lead="Dockerfile 보안 권고 아홉 항목을 줄이는 위험 기준으로 세 갈래로 짝지었습니다.",
)

GROUPS = [
    ("코드 축소", [
        ("최소 베이스 이미지", "scratch · distroless · digest", False),
        ("멀티스테이지 빌드", "컴파일러 제외 · 바이너리 복사", False),
        ("불필요한 코드 제외", "미사용 패키지·도구 제거", False),
    ]),
    ("권한 축소", [
        ("비root 사용자 지정", "USER 65532:65532 (숫자 UID)", False),
        ("setuid 바이너리 제외", "권한 상승 비트 제거", False),
        ("민감 마운트 회피", "실행 설정 /etc·/bin 차단", False),
    ]),
    ("변조·노출 차단", [
        ("RUN 편집 권한 제한", "임의 명령 실행 · 리뷰 필수", True),
        ("민감 데이터 층 제외", "삭제해도 아래층 잔존", False),
        ("필수 패키지 빌드 포함", "런타임 설치 금지 · 불변 이미지", False),
    ]),
]

# 1) 직각 커넥터 먼저 그리기 (z-order)
RX, RY, RW, RH = (W - 256) // 2, 100, 256, 48  # x=332
rcx = RX + RW // 2  # 460
BUS_Y, GY, GH = 168, 188, 44
gcx = [x + GW // 2 for x in GX]  # 160, 460, 760
d.line(rcx, RY + RH, rcx, BUS_Y, SOFT, 1.1)
d.line(gcx[0], BUS_Y, gcx[2], BUS_Y, SOFT, 1.1)
for cx in gcx:
    d.line(cx, BUS_Y, cx, GY, SOFT, 1.1)

for i, (gname, leaves) in enumerate(GROUPS):
    sx = GX[i] + 20
    last_cy = LY0 + (len(leaves) - 1) * LSTRIDE + LH // 2
    d.line(sx, GY + GH, sx, last_cy, SOFT, 1.1)
    for k in range(len(leaves)):
        cy = LY0 + k * LSTRIDE + LH // 2
        d.line(sx, cy, GX[i] + 36, cy, SOFT, 1.1)

# 2) 루트·묶음·잎 노드 그리기
d.box(RX, RY, RW, RH, "#161B22", RULE, 1.0)
fit("Dockerfile 공격 표면 축소", 14, RW - 16)
d.t(rcx, RY + 29, "Dockerfile 공격 표면 축소", 14, INK, KR, "middle", 600)

for i, (gname, leaves) in enumerate(GROUPS):
    fit(gname, 14, GW - 16)
    d.tone(GX[i], GY, GW, GH, INFO, 6, "14", 1.1)
    d.t(gcx[i], GY + 27, gname, 14, INFO, KR, "middle", 600)
    for k, (title, sub, focal) in enumerate(leaves):
        lx, ly = GX[i] + 36, LY0 + k * LSTRIDE
        fit(title, 13, LW - 16)
        fit(sub, 12, LW - 16)
        if focal:
            d.o.append(
                f'<rect x="{lx}" y="{ly}" width="{LW}" height="{LH}" rx="6" '
                f'fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>'
            )
            tcol = ACC
        else:
            d.box(lx, ly, LW, LH, "#161B22", RULE, 1.0)
            tcol = INK
        d.t(lx + LW / 2, ly + 25, title, 13, tcol, kr(title), "middle", 600)
        d.t(lx + LW / 2, ly + 46, sub, 12, MUTED, kr(sub), "middle")

d.legend(LY0 + 2 * LSTRIDE + LH + 28, [("권고 분류 축", INFO), ("가장 날카로운 경고 (RUN)", ACC)])
d.save(str(ASSETS / "06-02.dockerfile-practices.svg"))
print("ok 06-02 dockerfile-practices")
