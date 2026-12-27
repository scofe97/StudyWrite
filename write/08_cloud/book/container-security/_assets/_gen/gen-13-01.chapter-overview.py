# 타입 스펙: type-steps — 13-01 전체 5단계 지도. §1 이미지 프로파일(5축 정상 경계) → §2 eBPF 관측·BPF LSM 차단 → §3 도구 비교·경보 딜레마(focal) → §4 드리프트 방지(파일 지문·읽기 전용 루트) → §5 다층 보호 통합을 단일 수평 레일과 메달리온으로 배치한다.
# 사실 출처: 노트 §1(이미지 프로파일 5축·productsearch·openat·UID·syscall/cap), §2(tracepoint 비동기 경보·BPF LSM -EPERM·Linux 5.7+), §3(Falco·Tracee·Tetragon·KubeArmor·예방 vs 경보 5대 딜레마), §4(스캔 파일 지문 대조·readOnlyRootFilesystem·OverlayFS upperdir), §5(PSA·정적 격리·인라인 차단·불변 감사)
import sys
import pathlib

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, KR, MONO

W, H = 920, 444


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
            x += int(44 + w_lab)


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


d = D12(
    W, H, "STEPS · 13-01 OVERVIEW",
    "정상 프로파일에서 eBPF 차단과 드리프트 방지까지 5단계 지도",
    "13-01 전체 지도. 01 이미지 프로파일(5축 정상 경계)에서 02 eBPF 관측과 BPF LSM 동기 차단, "
    "핵심 판단 03 런타임 도구 비교와 경보 5대 딜레마, 04 스캔 파일 지문 기반 드리프트 방지, "
    "05 배포 전·정적·런타임·감사 다층 보호 통합으로 이어지는 5단계다.",
    lead="왼쪽 01부터 오른쪽 05까지 절 순서대로 읽습니다. 핵심 설계 분기는 03 도구·경보 판단입니다.",
)

# 레이아웃 공식 (W=920, n=5, 4px 그리드)
N = 5
STAGE_W = 168
START_X = (W - N * STAGE_W) // 2  # 40
RAIL_Y = 176
RAIL_H = 48
MED_CY = RAIL_Y + RAIL_H // 2     # 200
MED_R = 32
NUM_Y = 128

STAGES = [
    ("01", "§1", "5축",   "이미지 프로파일", "productsearch 기준", "네트워크·실행·UID",   False),
    ("02", "§2", "eBPF",  "관측 · LSM 차단", "tracepoint 경보",    "BPF LSM -EPERM",    False),
    ("03", "§3", "강제",  "도구 · 경보 판단", "Falco · Tetragon",  "예방 vs 5대 딜레마",  True),
    ("04", "§4", "지문",  "드리프트 방지",    "스캔 해시 대조",     "읽기 전용 루트 FS",   False),
    ("05", "§5", "다층",  "보호 계층 통합",   "PSA · 정적 격리",    "차단 · 불변 감사",    False),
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
    col = ACC if focal else INFO
    tcol = ACC if focal else INK

    # 상단 2자리 번호 + 수직 가이드
    d.t(cx, NUM_Y, num, 12, col, MONO, "middle", 600)
    d.line(cx, NUM_Y + 8, cx, MED_CY - MED_R - 4, ACC if focal else RULE, 1.2 if focal else 1.0)

    # 메달리온 (불투명 paper 마스크 → 외곽선)
    d.o.append(f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{PAPER}" stroke="none"/>')
    if focal:
        d.o.append(f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>')
    else:
        d.o.append(f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{INFO}14" stroke="{INFO}" stroke-width="1.2"/>')

    # 메달리온 중앙 토큰 (r=32 내부 완전 수용)
    fit(token, 12, 48)
    d.t(cx, MED_CY + 4, token, 12, tcol, kr(token), "middle", 600)

    # 하단 절 배지 + 제목 + 2줄 설명 (12~14px)
    d.t(cx, 260, sec, 12, col, MONO, "middle", 600)
    fit(title, 14, STAGE_W - 12)
    fit(sub1, 12, STAGE_W - 12)
    fit(sub2, 12, STAGE_W - 12)
    d.t(cx, 286, title, 14, tcol, kr(title), "middle", 600)
    d.t(cx, 312, sub1, 12, MUTED, kr(sub1), "middle")
    d.t(cx, 334, sub2, 12, MUTED, kr(sub2), "middle")

d.legend(388, [("순차 보호 단계 (§1·2·4·5)", INFO), ("핵심 판단 분기 (§3 도구·경보)", ACC)])
d.save(str(ASSETS / "13-01.chapter-overview.svg"))
print("ok 13-01 chapter-overview")
