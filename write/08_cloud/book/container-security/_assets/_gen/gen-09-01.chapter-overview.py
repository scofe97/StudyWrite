# 타입 스펙: type-steps — 09-01 전체 6단계 지도. §1 기본 root → §2 rootless → §3 --privileged(핵심 전환점 focal) → §4 민감 마운트 → §5 ns 공유 → §6 격리 기준을 단일 수평 레일과 메달리온으로 배치한다.
# 사실 출처: 노트 §1(UID 0·--user·USER), §2(user namespace·capability 스코핑), §3(--privileged·CAP_SYS_ADMIN·/dev·/sys·cgroup·seccomp·MAC 해제), §4(docker.sock·/ 마운트·BuildKit·Buildah), §5(hostPID vs 사이드카 경계), §6(최소 권한·PSA·네임스페이스 분리)
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, KR, MONO

W, H = 920, 440


class D12(D):
    """공용 dd.py 수정 없이 lead(y=74)와 legend(y+22) 한글 크기를 12px로 상향."""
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


def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


d = D12(
    W, H, "STEPS · 09-01 OVERVIEW",
    "설정 하나로 무너지는 격리 경계 6단계 지도",
    "09-01 전체 지도. 01 기본 root(UID 0)에서 출발해 02 rootless(userns), 핵심 위험 03 --privileged(ALL cap·/dev·seccomp·MAC), "
    "04 민감 마운트(docker.sock·/·BuildKit·Buildah), 05 ns 공유(hostPID 대 사이드카), 06 격리 기준(PSA·최소 권한)으로 이어지는 6단계다.",
    lead="기본 root 출발에서 rootless·특권·마운트·공유를 거쳐 최소 권한과 PSA 경계 기준으로 이어집니다.",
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
    ("01", "§1", "UID 0",  "기본 root",    "호스트 root 직결", "--user · USER",    False),
    ("02", "§2", "userns", "rootless",     "비root 매핑 격리", "cap 스코핑 한계",  False),
    ("03", "§3", "ALL",    "--privileged", "CAP_SYS_ADMIN",    "/dev·seccomp·MAC", True),
    ("04", "§4", "host /", "민감 마운트",   "docker.sock · /",  "BuildKit·Buildah", False),
    ("05", "§5", "PID",    "ns 공유",      "hostPID vs 앱",    "사이드카 경계",     False),
    ("06", "§6", "PSA",    "격리 기준",     "최소 권한 · 감사",  "네임스페이스 분리",  False),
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
    tsize = 13 if kr(title) == MONO else 14
    fit(title, tsize, STAGE_W - 12)
    fit(sub1, 12, STAGE_W - 12)
    fit(sub2, 12, STAGE_W - 12)
    d.t(cx, 286, title, tsize, tcol, kr(title), "middle", 600)
    d.t(cx, 312, sub1, 12, MUTED, kr(sub1), "middle")
    d.t(cx, 334, sub2, 12, MUTED, kr(sub2), "middle")

d.legend(384, [("단계", MUTED), ("핵심 위험 (--privileged)", ACC)])
d.save(str(ASSETS / "09-01.chapter-overview.svg"))
print("ok 09-01 chapter-overview")
