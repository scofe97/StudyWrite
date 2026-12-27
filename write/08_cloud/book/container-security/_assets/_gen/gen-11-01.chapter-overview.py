# 타입 스펙: type-steps — 11-01 전체 6단계 지도. §1 안전한 연결(TLS) → §2 키 쌍·X.509 → §3 CA·신뢰 사슬 → §4 핸드셰이크·mTLS(핵심 초점) → §5 클러스터·PKI·SPIFFE → §6~7 3요소·Spring 구성을 단일 수평 레일과 메달리온으로 배치한다.
# 사실 출처: 노트 §1(신원 확인·암호화·TLS 1.3), §2(X.509·SAN·암호화↔서명 반대 방향), §3(자체 서명 루트 CA·공개 vs 사설 CA·CSR), §4(TLS 1.3 ECDHE 대칭키 합의·mTLS·skip verify 금지), §5(Kubernetes 폐기 미지원·RBAC·SPIFFE SVID·cert-manager), §6~7(개인키·인증서·신뢰 CA·Spring PKCS12 Keystore/Truststore·Secret 마운트)
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, KR, MONO

W, H = 920, 440


class D12(D):
    """공용 dd.py 수정 없이 lead(y=74)와 legend(y+22) 한글 크기를 12px(폭 920의 1.3%)로 맞춘다."""
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w_lab = sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += int(44 + w_lab)


def kr(t):
    return KR if any("가" <= c <= "힣" for c in str(t)) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in str(t))
    assert w <= limit, (t, w, limit)


d = D12(
    W, H, "STEPS · 11-01 OVERVIEW",
    "TLS 기초부터 CA·mTLS·클러스터 PKI·Spring 구성까지 6단계 지도",
    "11-01 전체 6단계 지도. 01단계 §1 안전한 연결(신원 확인·암호화·TLS 1.3)에서 출발해 "
    "02단계 §2 키 쌍·X.509(암호화↔서명 반대 방향·SAN), 03단계 §3 CA·신뢰 사슬(자체 서명 종료·공개/사설 CA·CSR), "
    "핵심 04단계 §4 핸드셰이크·mTLS(ECDHE 대칭키 합의·양방향 신원 검증), "
    "05단계 §5 클러스터·PKI(Kubernetes 폐기 미지원·RBAC·SPIFFE 회전), "
    "06단계 §6~7 3요소·Spring(개인키·인증서·CA 분리·Secret 마운트)으로 이어진다.",
    lead="키와 인증서의 역할 구분에서 출발해 핸드셰이크·mTLS, 클러스터 회전, Spring 설정으로 이어집니다.",
)

# §2 레이아웃 공식 (W=920, n=6, 4px 그리드)
N = 6
STAGE_W = 144
START_X = (W - N * STAGE_W) // 2  # 28
RAIL_Y = 176
RAIL_H = 48
MED_CY = RAIL_Y + RAIL_H // 2     # 200
MED_R = 32
NUM_Y = 128

STAGES = [
    ("01", "§1",   "TLS",   "안전한 연결",   "신원 확인·암호화",   "TLS 1.3 표준",       False),
    ("02", "§2",   "X.509", "키 쌍·인증서",  "암호화↔서명 반대",  "SAN·공개키·만료",    False),
    ("03", "§3",   "CA",    "CA·신뢰 사슬",  "자체 서명 종료",     "공개·사설·CSR",      False),
    ("04", "§4",   "mTLS",  "핸드셰이크",    "ECDHE 대칭키 합의", "양방향 신원 검증",    True),
    ("05", "§5",   "SVID",  "클러스터·PKI",  "K8s 폐기 미지원",   "RBAC·SPIFFE 회전",   False),
    ("06", "§6~7", "p12",   "3요소·Spring",  "키·인증서·CA 분리", "Secret 볼륨 마운트",  False),
]

# 1) 연속 수평 레일 (화살표 없이 접촉 배치)
for i, (_, _, _, _, _, _, focal) in enumerate(STAGES):
    sx = START_X + i * STAGE_W
    if focal:
        d.o.append(f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" fill="{ACC}1C"/>')
        d.line(sx, RAIL_Y, sx + STAGE_W, RAIL_Y, ACC, 1.4)
        d.line(sx, RAIL_Y + RAIL_H, sx + STAGE_W, RAIL_Y + RAIL_H, ACC, 1.4)
    else:
        fill = PAPER2 if i % 2 == 0 else "#1D2430"
        d.o.append(f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" fill="{fill}"/>')
        d.line(sx, RAIL_Y, sx + STAGE_W, RAIL_Y, RULE, 0.8)
        d.line(sx, RAIL_Y + RAIL_H, sx + STAGE_W, RAIL_Y + RAIL_H, RULE, 0.8)

# 2) 번호·수직 가이드·불투명 마스크 메달리온·하단 카피
for i, (num, sec, token, title, sub1, sub2, focal) in enumerate(STAGES):
    cx = START_X + i * STAGE_W + STAGE_W // 2
    col = ACC if focal else MUTED
    tcol = ACC if focal else INK

    # 상단 2자리 번호 + 수직 가이드
    d.t(cx, NUM_Y, num, 12, col, MONO, "middle", 600)
    d.line(cx, NUM_Y + 8, cx, MED_CY - MED_R - 4, ACC if focal else RULE, 1.2 if focal else 1.0)

    # 메달리온 (불투명 paper 마스크 → 외곽선)
    d.o.append(f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{PAPER}" stroke="none"/>')
    if focal:
        d.o.append(f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>')
    else:
        d.o.append(f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{PAPER2}" stroke="{MUTED}" stroke-width="1.2"/>')

    # 메달리온 중앙 토큰 (r=32 내부에 완전히 수용)
    fit(token, 12, 48)
    d.t(cx, MED_CY + 4, token, 12, tcol, MONO, "middle", 600)

    # 하단 절 배지 + 제목 + 2줄 설명 (12~14px)
    d.t(cx, 260, sec, 12, col, MONO, "middle", 600)
    fit(title, 14, STAGE_W - 12)
    fit(sub1, 12, STAGE_W - 12)
    fit(sub2, 12, STAGE_W - 12)
    d.t(cx, 288, title, 14, tcol, kr(title), "middle", 600)
    d.t(cx, 314, sub1, 12, MUTED, kr(sub1), "middle")
    d.t(cx, 336, sub2, 12, MUTED, kr(sub2), "middle")

d.legend(384, [("단계", MUTED), ("핵심 (핸드셰이크·mTLS)", ACC)])
d.save(str(ASSETS / "11-01.chapter-overview.svg"))
print("ok 11-01 chapter-overview")
