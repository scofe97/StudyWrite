# 타입 스펙: type-dp-security-matrix — 컴포넌트·환경 5행 × TLS 3요소(개인키·자기 인증서·신뢰 CA 인증서) 3열의 배치·취급 매트릭스. 커넥터 없이 셀 값과 상태색으로 역할 차이를 대조한다. 초점은 Spring Boot 앱의 개인키(Keystore Secret 마운트 · 이미지 포함 금지).
# 사실 출처: 노트 §4(단방향 TLS 클라이언트), §5(mTLS 클러스터·SPIFFE X509-SVID), §6(구성 요소별 3요소: 개인키 비공개·인증서 자유 배포·신뢰 CA 검증 기준), §7(Spring Keystore/Truststore PKCS12·Secret 마운트·서비스 메시 위임)
# Layout conventions: 스펙 §2 공식 준수. LP=20 CW=208 GAP=16 RW=208 RG=16 RP=20 → W=920. HEAD_Y=100 h=52, ROW_Y0=168 row_h=64 stride=72(5행 rows_bottom=520), LEGEND_Y=540, H=592. 커넥터 없음. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO

LP, CW, GAP, RW, RG, RP = 20, 208, 16, 208, 16, 20
N_ROLES, N_COMPS = 3, 5
W = LP + CW + GAP + N_ROLES * RW + (N_ROLES - 1) * RG + RP   # 920
HEAD_Y, HEAD_H = 100, 52
ROW_Y0, ROW_H, ROW_STRIDE = 168, 64, 72
ROWS_BOTTOM = ROW_Y0 + (N_COMPS - 1) * ROW_STRIDE + ROW_H     # 520
LEGEND_Y = ROWS_BOTTOM + 20                                   # 540
H = LEGEND_Y + 52                                             # 592


class D12(D):
    """공용 dd.py 수정 없이 lead(y=74)와 legend(y+22) 한글 크기를 12px로 맞춘다."""
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w_lab = sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += int(40 + w_lab)
        assert x <= s.w - 16, f"legend overflow: {x}"


def kr(t):
    return KR if any("가" <= c <= "힣" for c in str(t)) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in str(t))
    assert w <= limit, (t, w, limit)


def rx(j):
    return LP + CW + GAP + j * (RW + RG)


def ry(k):
    return ROW_Y0 + k * ROW_STRIDE


d = D12(
    W, H, "SECURITY MATRIX · 11-01 §6~7",
    "컴포넌트별 TLS 3요소(개인키·인증서·신뢰 CA) 배치 매트릭스",
    "취급 원칙, 단방향 TLS 클라이언트, mTLS 컴포넌트, Spring Boot 앱, 서비스 메시 파드 5행과 "
    "개인키, 자기 인증서, 신뢰 CA 인증서 3열의 배치 매트릭스. "
    "개인키는 외부 유출 금지 시크릿이며 Spring Boot에서는 Keystore(.p12)로 마운트하고 이미지에 넣지 않는다(초점). "
    "자기 인증서는 자유 배포하고 신뢰 CA 인증서는 상대 검증 기준으로 등록한다. 서비스 메시 파드에서는 프록시가 3요소를 자동 관리한다.",
    lead="도구마다 파일 이름은 달라도 역할은 비공개 개인키, 배포용 자기 인증서, 검증용 신뢰 CA 셋으로 갈립니다.",
)

# 1) 헤더 행
d.box(LP, HEAD_Y, CW, HEAD_H, PAPER2)
d.t(LP + CW / 2, HEAD_Y + 23, "구성 요소 · 상황", 13, INK, KR, "middle", 600)
d.t(LP + CW / 2, HEAD_Y + 42, "3요소 배치 대상", 12, MUTED, KR, "middle")

ROLES = [
    ("개인키", "비공개 시크릿"),
    ("자기 인증서", "자유 배포 · 신원 증명"),
    ("신뢰 CA 인증서", "상대 검증 기준"),
]
for j, (name, sub) in enumerate(ROLES):
    fit(name, 14, RW - 16); fit(sub, 12, RW - 16)
    d.box(rx(j), HEAD_Y, RW, HEAD_H, PAPER2)
    d.t(rx(j) + RW / 2, HEAD_Y + 23, name, 14, INK, KR, "middle", 600)
    d.t(rx(j) + RW / 2, HEAD_Y + 42, sub, 12, MUTED, KR, "middle")

# 2) 행 라벨
COMPS = [
    ("취급 원칙", "경계 · 공유 여부"),
    ("단방향 TLS 클라이언트", "브라우저 · 호출자"),
    ("mTLS 컴포넌트", "K8s · etcd · 서버"),
    ("Spring Boot 앱", "직접 TLS 설정"),
    ("서비스 메시 파드", "사이드카 · 앱 분리"),
]
for k, (name, hint) in enumerate(COMPS):
    y = ry(k)
    fit(name, 13, CW - 20); fit(hint, 12, CW - 20)
    d.box(LP, y, CW, ROW_H)
    d.t(LP + 14, y + 27, name, 13, INK, kr(name), "start", 600)
    d.t(LP + 14, y + 48, hint, 12, MUTED, kr(hint), "start")


def cell(k, j, val, sub, col=None, focal=False):
    x, y = rx(j), ry(k)
    fit(val, 13, RW - 16); fit(sub, 12, RW - 16)
    if focal:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{RW}" height="{ROW_H}" rx="6" '
            f'fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>'
        )
        tc = ACC
    elif col:
        d.tone(x, y, RW, ROW_H, col, 6, "14", 1.1)
        tc = col
    else:
        d.box(x, y, RW, ROW_H)
        tc = MUTED
    d.t(x + RW / 2, y + 27, val, 13, tc, kr(val), "middle", 600)
    d.t(x + RW / 2, y + 48, sub, 12, MUTED, kr(sub), "middle")


# Row 0: 취급 원칙
cell(0, 0, "외부 공유 금지", "소유자만 복호화·서명", BAD)
cell(0, 1, "자유롭게 배포", "신원·공개키 전달", OK)
cell(0, 2, "상대 검증 기준", "신뢰 저장소에 등록", INFO)

# Row 1: 단방향 TLS 클라이언트
cell(1, 0, "불필요", "서버만 신원 증명", None)
cell(1, 1, "불필요", "인증서 제출 없음", None)
cell(1, 2, "필수 · OS/cacerts", "서버 CA 서명 검증", INFO)

# Row 2: mTLS 컴포넌트
cell(2, 0, "필수 · 개별 분리", "Secret · 제한 권한", BAD)
cell(2, 1, "필수 · 상대에 제시", "SAN · 자동 회전", OK)
cell(2, 2, "필수 · 사설 CA", "양방향 서명 검증", INFO)

# Row 3: Spring Boot 앱 (초점: 개인키 이미지 포함 금지)
cell(3, 0, "Keystore (.p12)", "Secret 마운트·이미지 금지", ACC, focal=True)
cell(3, 1, "Keystore (.p12)", "리프 + 중간 CA 체인", OK)
cell(3, 2, "Truststore (.p12)", "mTLS·외부 사설 CA 검증", INFO)

# Row 4: 서비스 메시 파드
cell(4, 0, "프록시 자동 관리", "앱 컨테이너 미보관", OK)
cell(4, 1, "X509-SVID 자동", "사이드카가 mTLS 제시", OK)
cell(4, 2, "Trust Bundle 자동", "앱은 평문 HTTP 통신", INFO)

d.legend(LEGEND_Y, [
    ("비공개 · 유출 금지", BAD),
    ("배포 · 자동 관리", OK),
    ("신뢰 CA · 검증 기준", INFO),
    ("핵심 (이미지 포함 금지)", ACC),
])
d.save(str(ASSETS / "11-01.three-things.svg"))
print("ok 11-01 three-things")
