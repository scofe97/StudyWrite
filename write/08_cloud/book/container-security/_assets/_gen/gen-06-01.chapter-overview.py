# 타입 스펙: type-steps — 06-01 전체 흐름 지도. §1 구성 요소, §2 OCI 규격, §3 빌드 권한, §4 레이어 잔존(focal), §5 저장과 식별을 5단계 수평 레일로 잇는다.
# 사실 출처: 노트 §1(rootfs·config·실행 시점 덮어쓰기), §2(OCI 3대 명세·skopeo·umoci unpack·번들), §3(docker.sock·root 데몬·데몬 없는 대안), §4(RUN rm·.wh.* whiteout·하위 층 blob 잔존·.history), §5(blob·manifest·가변 태그 vs 불변 @sha256 다이제스트).
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, esc, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, KR, MONO

W, H = 920, 428


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


class D12(D):
    """W=920 에서 kr-ratio 100% 확보를 위해 lead·legend 를 12px 로 상향한 지역 서브클래스."""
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
            x += 48 + sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab)


d = D12(
    W, H, "STEPS · 06-01 OVERVIEW",
    "이미지 해부 5단계 — 구성·번들·빌드·레이어 잔존·식별",
    "06-01 전체 5단계 흐름. 01 구성 요소(rootfs와 config), 02 OCI 규격(umoci unpack 번들 변환), "
    "03 빌드 권한(docker.sock과 root 데몬 위험, 데몬 없는 대안), 04 레이어 잔존(rm 뒤에도 .wh.* 아래 하위 층 blob 노출 — 이 편의 핵심 보안 함정), "
    "05 저장과 식별(가변 태그 vs 불변 @sha256 다이제스트)로 이어진다.",
    lead="왼쪽 01단계부터 순서대로 읽습니다. 주황 강조인 04단계(레이어 잔존)가 이 편의 핵심 보안 함정입니다.",
)

STEPS = [
    ("01", "§1", "구성 요소", ["루트 파일시스템", "실행 설정 분리"], "rootfs + config", False),
    ("02", "§2", "OCI 규격", ["이미지→번들 변환", "runc 실행 계약"], "umoci unpack", False),
    ("03", "§3", "빌드 권한", ["소켓·root 데몬", "데몬 없는 대안"], "docker.sock", False),
    ("04", "§4", "레이어 잔존", ["rm 뒤 .wh.* 가림", "하위 층·이력 잔존"], "하위 층 blob 노출", True),
    ("05", "§5", "저장과 식별", ["blob·매니페스트", "태그 vs 다이제스트"], ":1.0 vs @sha256", False),
]

START_X = 40
STAGE_W = 168
RAIL_Y, RAIL_H = 156, 40
MED_CY, MED_R = RAIL_Y + RAIL_H / 2, 24

for i, (num, sec, title, desc_lines, val, focal) in enumerate(STEPS):
    sx = START_X + i * STAGE_W
    cx = sx + STAGE_W / 2
    col = ACC if focal else INFO

    # 연속 수평 레일 구간
    if focal:
        d.o.append(f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" fill="{ACC}1F"/>')
        d.line(sx, RAIL_Y, sx + STAGE_W, RAIL_Y, ACC, 1.2)
        d.line(sx, RAIL_Y + RAIL_H, sx + STAGE_W, RAIL_Y + RAIL_H, ACC, 1.2)
    else:
        seg_fill = "#161B22" if i % 2 == 0 else "#1B222C"
        d.o.append(f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" fill="{seg_fill}"/>')
        d.line(sx, RAIL_Y, sx + STAGE_W, RAIL_Y, RULE, 0.9)
        d.line(sx, RAIL_Y + RAIL_H, sx + STAGE_W, RAIL_Y + RAIL_H, RULE, 0.9)

    # 단계 번호 + 수직 가이드
    d.t(cx, 114, num, 13, ACC if focal else MUTED, MONO, "middle", 600)
    d.line(cx, 122, cx, 146, ACC if focal else RULE, 1.1)

    # 불투명 PAPER 마스크 + 메달리온 원 + 절 번호
    d.o.append(f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{PAPER}" stroke="none"/>')
    if focal:
        d.o.append(f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>')
    else:
        d.o.append(f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{INFO}14" stroke="{INFO}" stroke-width="1.2"/>')
    d.t(cx, MED_CY + 5, sec, 14, col, MONO, "middle", 600)

    # 제목 + 2줄 설명
    fit(title, 14, STAGE_W - 16)
    d.t(cx, 232, title, 14, ACC if focal else INK, KR, "middle", 600)
    for k, line in enumerate(desc_lines):
        fit(line, 12, STAGE_W - 12)
        d.t(cx, 256 + k * 20, line, 12, MUTED, KR, "middle")

    # 핵심 실물 값 상자
    pw = 148
    fit(val, 12, pw - 12)
    d.tone(cx - pw / 2, 296, pw, 30, col, 6, "14", 1.3 if focal else 1.0)
    d.t(cx, 316, val, 12, col, kr(val), "middle", 600)

d.legend(380, [("절별 흐름 단계", INFO), ("핵심 보안 함정 (§4)", ACC)])
d.save(str(ASSETS / "06-01.chapter-overview.svg"))
print("ok 06-01 chapter-overview")
