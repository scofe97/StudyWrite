# 타입 스펙: type-dp-security-matrix — 단일 이미지(productsearch)에 병렬로 적용하는 다섯 가지 독립 관찰 축(네트워크 트래픽 · 실행 파일 · 파일 접근 · 사용자 ID · 시스템 콜·capability)과 각 축의 정상 허용 기준·이상 탐지 신호를 5행 2열 비교 행렬로 배치한다. 중첩 위계가 아닌 독립된 병렬 행 구조이며 focal 은 5축 정상 기준 셀(관측 후 제거 검증을 거쳐 적용하는 최소 권한 경계).
# 사실 출처: 노트 §1(이미지 단위 프로파일·productsearch 복제 컨테이너 병렬 적용·5개 독립 관찰 축·네트워크 인그레스/상품 DB·productsearch 단일 바이너리 vs bash/sh/zsh·기록 모드 수집 허용 파일 경로·단일 비root UID 고정·커널 검사 capability 관측 예시 제거 검증 후 seccomp/AppArmor 적용).
# Layout conventions: W=920 H=592, 좌측 축 열 x=24 w=208, 정상 열 x=244 w=320, 이상 열 x=576 w=320 (열 간격 12px), 헤더 y=100 h=48, 5행 stride=72(y=160·232·304·376·448, h=64), 범례 y=536. 모든 좌표 4의 배수. 커넥터 없음.
import sys
import pathlib

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO, PAPER2

W, H = 920, 592


class D12(D):
    """공용 dd.py 수정 없이 lead와 legend 한글을 12px(폭 920의 1.3%)로 맞춘다."""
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
            x += int(40 + w_lab)


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def width_of(t, size):
    return sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)


def fit(t, size, limit):
    w = width_of(t, size)
    assert w <= limit, (t, w, limit)


d = D12(
    W, H, "MATRIX · 13-01 §1",
    "이미지 프로파일 다섯 독립 축의 정상 기준과 이상 신호",
    "같은 이미지(productsearch)에서 띄운 모든 컨테이너에 독립된 5개 관찰 축을 병렬 적용한다. "
    "포함 관계가 아닌 각 행에서 1 네트워크 트래픽, 2 실행 파일, 3 파일 접근, 4 사용자 ID, "
    "5 시스템 콜과 capability의 정상 허용 기준과 이상 탐지 신호를 나란히 대조한다.",
    lead="기준 이미지: productsearch (복제 컨테이너 전체 병렬 적용) — 포함 관계가 아닌 5개 독립 관찰 면입니다.",
)

# 열 좌표 (4의 배수, 우측 끝 896)
C0_X, C0_W = 24, 208
C1_X, C1_W = 244, 320
C2_X, C2_W = 576, 320
HY, HH = 100, 48

# 헤더 행
HEADERS = [
    (C0_X, C0_W, "관찰 축", "독립 5축 (병렬 적용)", PAPER2, RULE, INK),
    (C1_X, C1_W, "정상 허용 기준", "productsearch 기준", PAPER2, RULE, OK),
    (C2_X, C2_W, "이상 탐지 신호", "프로파일 이탈 감지", PAPER2, RULE, BAD),
]
for hx, hw, t1, t2, fill, stroke, tc in HEADERS:
    d.box(hx, HY, hw, HH, fill, stroke, 1.0)
    fit(t1, 13, hw - 24)
    fit(t2, 12, hw - 24)
    d.t(hx + hw // 2, HY + 20, t1, 13, tc, kr(t1), "middle", 600)
    d.t(hx + hw // 2, HY + 40, t2, 12, MUTED, kr(t2), "middle")

# 독립 5행 데이터 (nginx 값 미혼입, 순수 productsearch 기준)
ROWS = [
    (
        "1 네트워크 트래픽", "통신 경로",
        "인그레스 수신 · 상품 DB 조회", "공통 로깅 · 헬스체크만 허용",
        "규칙 밖 외부 연결 시도", "미등록 목적지 송신",
        False,
    ),
    (
        "2 실행 파일", "프로세스 기동",
        "productsearch 단일 바이너리", "불변 운영 · 셸 접속 금지",
        "bash · sh · zsh 실행", "미등록 바이너리 기동",
        False,
    ),
    (
        "3 파일 접근", "경로 열기",
        "기록 모드 수집 허용 경로", "설정 · 공유 라이브러리 한정",
        "허용 집합 밖 openat 호출", "민감 파일 읽기 · 쓰기",
        False,
    ),
    (
        "4 사용자 ID", "실행 신원",
        "단일 비root UID 고정", "실행 중 신원 전환 없음",
        "타 UID 전환 · root(0) 출현", "권한 상승 징후",
        False,
    ),
    (
        "5 시스템 콜 · capability", "커널 권한",
        "제거 검증 후 최소 집합 적용", "관측 예시 선별 → seccomp · AppArmor",
        "집합 밖 커널 호출", "미허용 capability 요청",
        True,
    ),
]

ROW_Y0, ROW_H, ROW_STRIDE = 160, 64, 72

for i, (ax1, ax2, n1, n2, a1, a2, focal) in enumerate(ROWS):
    y = ROW_Y0 + i * ROW_STRIDE

    # 열 0: 독립 관찰 축 (INFO)
    d.tone(C0_X, y, C0_W, ROW_H, INFO, 6, "12", 1.1)
    fit(ax1, 13, C0_W - 24)
    fit(ax2, 12, C0_W - 24)
    d.t(C0_X + 16, y + 26, ax1, 13, INK, kr(ax1), "start", 600)
    d.t(C0_X + 16, y + 48, ax2, 12, MUTED, kr(ax2), "start")

    # 열 1: 정상 허용 기준 (행 5는 focal ACC, 나머지 OK)
    if focal:
        d.tone(C1_X, y, C1_W, ROW_H, ACC, 6, "1F", 1.5)
        tc1 = ACC
    else:
        d.tone(C1_X, y, C1_W, ROW_H, OK, 6, "12", 1.1)
        tc1 = OK
    fit(n1, 13, C1_W - 28)
    fit(n2, 12, C1_W - 28)
    d.t(C1_X + 16, y + 26, n1, 13, tc1, kr(n1), "start", 600)
    d.t(C1_X + 16, y + 48, n2, 12, MUTED, kr(n2), "start")

    # 열 2: 이상 탐지 신호 (BAD)
    d.tone(C2_X, y, C2_W, ROW_H, BAD, 6, "12", 1.1)
    fit(a1, 13, C2_W - 28)
    fit(a2, 12, C2_W - 28)
    d.t(C2_X + 16, y + 26, a1, 13, BAD, kr(a1), "start", 600)
    d.t(C2_X + 16, y + 48, a2, 12, MUTED, kr(a2), "start")

d.legend(536, [
    ("독립 관찰 축", INFO),
    ("정상 허용 기준", OK),
    ("최소 권한 검증 (핵심)", ACC),
    ("이상 탐지 신호", BAD),
])
d.save(str(ASSETS / "13-01.image-profiles.svg"))
print("ok 13-01 image-profiles")
