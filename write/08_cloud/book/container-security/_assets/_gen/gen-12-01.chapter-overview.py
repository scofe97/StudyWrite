# 타입 스펙: type-layers — 12-01 전체 5층 개념 지도. 위에서 아래로 §1 시크릿 성질·키 회귀, §2 전달 5경로, §3 Kubernetes Secret·ESO·CSI, §4 호스트 root 천장(초점 focal), §5 Spring 앱 순환을 쌓아 전달 방식과 격리 경계의 관계를 보인다.
# 사실 출처: 노트 §1(구간별 기밀성·폐기와 순환·독립 생애주기·최소 노출 4성질, 복호화 키 회귀), §2(5경로, 빌드 탈락, env 순환 불가, tmpfs noswap 마운트 선호), §3(etcd 기본 비암호화 protobuf, KMS v2 봉투 암호화, ESO vs CSI Driver), §4(mount -t tmpfs, /proc/<PID>/environ, hostUsers: false 피해 축소), §5(configtree:, subPath 제외, @RefreshScope, Actuator show-values)
# Layout conventions: W=920 H=592, 왼쪽 방향 화살표 x=20(y=124→504), 절 칩 cx=64, 층 상자 x=108 w=788 h=68 stride=80(y=120·200·280·360·440), 범례 y=536. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 592


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def width_of(t, size):
    return sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)


def fit(t, size, limit):
    w = width_of(t, size)
    assert w <= limit, (t, w, limit)


class D12(D):
    """공용 dd.py 수정 없이 lead와 legend 한글 크기를 12px(폭 920의 1.3%)로 맞춘다."""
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
    W, H, "LAYERS · 12-01 OVERVIEW",
    "시크릿 성질부터 전달 경로, K8s·root 천장, Spring 순환까지 다섯 층입니다",
    "12-01 전체 5층 지도. 위에서 아래로 §1 시크릿 성질과 복호화 키 회귀, §2 컨테이너 전달 5경로(tmpfs 파일 마운트 선호), "
    "§3 Kubernetes Secret(etcd KMS v2·ESO·CSI Driver), §4 호스트 root 천장(tmpfs·/proc 열람과 hostUsers: false 경계), "
    "§5 Spring 앱 소비와 순환(configtree:·@RefreshScope·Actuator 마스킹)으로 이어진다.",
    lead="전달 경로를 아무리 고도화해도 4층 호스트 root 천장이 열리면 평문이 노출됩니다.",
)

# 왼쪽 하향 진행 화살표
d.arrow([(20, 124), (20, 504)], MUTED, "ar", 1.5)
d.t(108, 108, "전개 방향: 위(성질 · 전달 5경로) → 아래(클러스터 · root 천장 · Spring 순환)", 12, MUTED, KR, "start")

LX, LW, LH, STRIDE = 108, 788, 68, 80
LAYERS = [
    ("§1", "성질", "시크릿 4성질", "기밀성 · 폐기·순환 · 독립 수명 · 최소 노출", "복호화 키 전달 회귀", INFO, False),
    ("§2", "경로", "전달 5경로", "이미지 탈락 · env 순환불가 · tmpfs(noswap)", "호스트 갱신 · 무중단 기반", OK, False),
    ("§3", "플랫폼", "K8s · ESO·CSI", "etcd KMS v2 · ExternalSecret · CSI 직결", "기본 비암호화 저장 주의", INFO, False),
    ("§4", "천장", "호스트 root", "mount -t tmpfs · /proc/<PID>/environ 열람", "hostUsers: false 로 피해 축소", ACC, True),
    ("§5", "앱", "Spring 순환", "configtree:/etc/secrets/ · @RefreshScope", "subPath 제외 · 마스킹 점검", WARN, False),
]

for i, (sec, tag, title, mech, note, c, focal) in enumerate(LAYERS):
    y = 120 + i * STRIDE
    cy = y + LH // 2
    d.chip(64, cy, sec, c if focal else MUTED, 12, 6)
    fit(title, 14, 140)
    fit(mech, 13, 360)
    fit(note, 13, 240)
    assert (LX + 180 + width_of(mech, 13) + 16) <= (LX + LW - 16 - width_of(note, 13)), (mech, note)
    if focal:
        d.o.append(f'<rect x="{LX}" y="{y}" width="{LW}" height="{LH}" rx="6" fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>')
    else:
        d.tone(LX, y, LW, LH, c, 6, "14", 1.1)
    d.t(LX + 16, y + 26, tag, 12, c, kr(tag), "start", 600)
    d.t(LX + 16, y + 50, title, 14, ACC if focal else INK, KR, "start", 600)
    d.line(LX + 164, y + 12, LX + 164, y + LH - 12, RULE, 0.8)
    d.t(LX + 180, y + 40, mech, 13, INK, kr(mech), "start", 600)
    d.t(LX + LW - 16, y + 40, note, 13, MUTED, kr(note), "end")

d.legend(536, [
    ("기초 · 플랫폼", INFO),
    ("선호 전달 경로", OK),
    ("호스트 root 천장 (초점)", ACC),
    ("앱 순환 · 점검", WARN),
])
d.save(str(ASSETS / "12-01.chapter-overview.svg"))
print("ok 12-01 chapter-overview")
