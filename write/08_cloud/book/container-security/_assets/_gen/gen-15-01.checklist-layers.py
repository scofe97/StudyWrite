# 타입 스펙: type-layers — 19개 보안 체크리스트를 안쪽에서 바깥으로 다섯 계층(실행 권한 6 · 이미지·공급망 5 · 커널 격리 2 · 통신·시크릿 3 · 호스트·클라우드 2)으로 묶고, 전체를 가로지르는 런타임 축 1개(focal)를 오른쪽에 배치한다.
# 사실 출처: 노트 §2(L1 비root·--privileged·capability·읽기 전용·민감 마운트·자원 한계, L2 최소 베이스·CI/CD 분리·스캔+재빌드·불변성·어드미션, L3 seccomp·AppArmor·SELinux, L4 mTLS·네트워크 정책·시크릿, L5 전용 호스트·보안 릴리스·CSPM·CIS, 런타임 보호·드리프트 방지)
# Layout conventions: W=920 H=620, 왼쪽 방향 화살표 x=24, 5개 층 x=56 w=696 h=76 stride=88(y=100+88i), 런타임 축 x=776 w=128, 범례 y=560. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER, INK, MUTED, SOFT, RULE, ACC, INFO, KR, MONO

W, H = 920, 620


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def tw(t, size):
    return sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)


def fit(t, size, limit):
    w = tw(t, size)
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


BX, BW, BH, STRIDE, Y0 = 56, 696, 76, 88, 100
RX, RW = 776, 128

d = D12(
    W, H, "LAYERS · 15-01 §2",
    "19개 체크리스트는 5개 계층 사전 차단과 1개 런타임 축으로 나뉩니다",
    "안쪽에서 바깥으로 L1 실행 권한 6항목, L2 이미지·공급망 5항목, L3 커널 격리 2항목, "
    "L4 통신·시크릿 3항목, L5 호스트·클라우드 2항목(합 18항목)을 쌓고, "
    "전체를 가로지르는 런타임 축 1항목(런타임 보호·드리프트 방지)을 오른쪽에 배치한다.",
    lead="안쪽(프로세스 권한)에서 바깥(호스트·클라우드)으로 쌓고, 실행 중 탐지·차단은 오른쪽 축이 가로지릅니다.",
)

LAYERS = [
    ("L1", "실행 권한 (6)",
     ["비root", "--privileged", "capability", "읽기 전용", "민감 마운트", "자원 한계"],
     "가장 안쪽 경계 · docker.sock 배제 · cgroup 제한"),
    ("L2", "이미지·공급망 (5)",
     ["최소 베이스", "CI/CD 분리", "스캔+재빌드", "불변성", "어드미션"],
     "scratch·distroless · 빌드 시점 고정 · PSA·VAP·Kyverno"),
    ("L3", "커널 격리 (2)",
     ["seccomp", "AppArmor", "SELinux"],
     "기본 프로파일에서 앱별 맞춤 정책으로 강화"),
    ("L4", "통신·시크릿 (3)",
     ["상호 TLS", "네트워크 정책", "시크릿 관리"],
     "mTLS(코드·메시 무관) · tmpfs·암호화·순환"),
    ("L5", "호스트·클라우드 (2)",
     ["전용 호스트·패치", "CSPM", "CIS 벤치마크"],
     "전용 OS·보안 릴리스 · Linux·Docker·K8s 기준"),
]

CHIP_X = BX + 168
for i, (tag, name, chips, sub) in enumerate(LAYERS):
    y = Y0 + i * STRIDE
    fit(name, 14, 144)
    d.tone(BX, y, BW, BH, INFO, 6, "12", 1.0)
    d.t(BX + 14, y + 26, tag, 12, INFO, MONO, "start", 600)
    d.t(BX + 14, y + 52, name, 14, INK, KR, "start", 600)
    x = CHIP_X
    for c in chips:
        w = tw(c, 12) + 12
        d.o.append(f'<rect x="{x:.1f}" y="{y + 12}" width="{w:.1f}" height="24" rx="4" fill="{PAPER}" stroke="{INFO}" stroke-width="0.9"/>')
        d.t(x + w / 2, y + 28, c, 12, INK, kr(c))
        x += w + 6
    assert x - 6 <= BX + BW - 10, (name, x)
    fit(sub, 13, BX + BW - 12 - CHIP_X)
    d.t(CHIP_X, y + 60, sub, 13, MUTED, kr(sub), "start")

# 런타임 축: 5개 계층 전체를 옆에서 가로지름 (focal)
bar_h = 4 * STRIDE + BH
d.tone(RX, Y0, RW, bar_h, ACC, 6, "1F", 1.5)
mid = Y0 + bar_h // 2
d.t(RX + RW / 2, mid - 80, "런타임 축 (1)", 14, ACC, KR, "middle", 600)
d.t(RX + RW / 2, mid - 54, "실행 중 감시·차단", 12, MUTED, KR, "middle")
for k, c in enumerate(["런타임 보호", "드리프트 방지"]):
    w = tw(c, 12) + 14
    assert w <= RW - 12, (c, w)
    yy = mid - 24 + k * 40
    d.o.append(f'<rect x="{RX + (RW - w) / 2:.1f}" y="{yy}" width="{w:.1f}" height="24" rx="4" fill="{PAPER}" stroke="{ACC}" stroke-width="0.9"/>')
    d.t(RX + RW / 2, yy + 16, c, 12, INK, KR)
d.t(RX + RW / 2, mid + 76, "BPF LSM 거부", 12, ACC, kr("BPF LSM 거부"), "middle", 600)

for i in range(5):
    cy = Y0 + i * STRIDE + BH // 2
    d.line(BX + BW, cy, RX, cy, ACC, 1.2, "3 4")
    d.o.append(f'<circle cx="{BX + BW}" cy="{cy}" r="3" fill="{ACC}"/>')

# 왼쪽 방향 화살표: 안쪽 → 바깥쪽
d.t(24, Y0 + 12, "안쪽", 12, MUTED, KR, "middle", 600)
d.arrow([(24, Y0 + 24), (24, Y0 + bar_h - 24)], SOFT, "soft", 1.4)
d.t(24, Y0 + bar_h - 4, "바깥", 12, MUTED, KR, "middle", 600)

d.legend(Y0 + bar_h + 32, [
    ("5개 계층 · 사전 예방 (18항목)", INFO),
    ("런타임 축 · 실행 중 감시·차단 (1항목 · 초점)", ACC),
])
d.save(str(ASSETS / "15-01.checklist-layers.svg"))
print("ok 15-01 checklist-layers")
