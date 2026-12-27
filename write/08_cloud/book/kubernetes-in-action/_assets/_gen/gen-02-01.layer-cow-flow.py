# 02-01 §4 이미지 레이어와 Copy-on-Write — 해시 공유에서 실행 시 CoW 복사까지의 흐름
# 타입 스펙: type-architecture — 좌→우 3단계(이미지 manifest 해시 참조 → 디스크 공유 읽기 전용 베이스 →
#           컨테이너 A 수정(copy-up) / 컨테이너 B 직독(lowerdir, upperdir 미경유))를 연결한다.
import sys
sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 540
assert W % 4 == 0 and H % 4 == 0

d = D(W, H, "KUBERNETES IN ACTION · 02-01",
      "해시로 베이스를 공유하고 수정 시에만 복사한다",
      "두 이미지 manifest 가 같은 sha256 해시로 디스크의 읽기 전용 베이스 레이어 한 벌을 공유하고 고유 레이어는 별도 저장한다. "
      "실행 중 컨테이너 A 는 수정 순간에만 자기 쓰기 레이어로 copy-up 하고, "
      "컨테이너 B 는 쓰기 레이어를 거치지 않고 공유 베이스 원본(lowerdir)을 직접 읽는다.",
      lead="저장 단위는 레이어이고, 격리는 수정 시점 복사(Copy-on-Write)가 맡습니다")

# ── 3개 단계 구역 (좌 → 우, 구역 2~3 사이 84px 통로 확보로 라벨 겹침 제거) ─
Z1 = (24, 100, 212, 368)    # 24..236
Z2 = (264, 100, 260, 368)   # 264..524
Z3 = (612, 100, 324, 368)   # 612..936 (통로 524..612 = 88px)

for (zx, zy, zw, zh), zlab in (
    (Z1, "1. 이미지 manifest"),
    (Z2, "2. 읽기 전용 이미지 레이어"),
    (Z3, "3. 컨테이너 실행 (A 수정 · B 읽기)"),
):
    d.box(zx, zy, zw, zh, PAPER2, RULE, 0.9, 8)
    d.t(zx + 14, zy + 24, zlab, 13, SOFT, KR, "start", 600)

# ── 구역 1: 이미지 manifest 2개 (색 통일: 공유 베이스 참조는 INFO) ────────
MX, MW, MH = 36, 188, 96
M1_Y, M2_Y = 148, 280

def manifest_card(y, name, h1, l1, h2, l2):
    d.tone(MX, y, MW, MH, INFO, r=6, op="12", sw=1.2)
    d.t(MX + MW // 2, y + 26, name, 13, INFO, KR, "middle", 600)
    d.t(MX + 12, y + 54, h1, 12, INFO, MONO, "start", 600)
    d.t(MX + MW - 12, y + 54, l1, 13, INFO, KR, "end", 600)
    d.t(MX + 12, y + 78, h2, 12, MUTED, MONO, "start")
    d.t(MX + MW - 12, y + 78, l2, 13, MUTED, KR, "end")

manifest_card(M1_Y, "이미지 A manifest", "91d5cf66…", "공유 베이스", "a1b2…", "고유 레이어")
manifest_card(M2_Y, "이미지 B manifest", "91d5cf66…", "공유 베이스", "e5f6…", "고유 레이어")

d.t(MX + MW // 2, 412, "manifest = 해시 목록", 13, MUTED, KR, "middle")

# ── 구역 2: 공유 베이스 레이어 (lowerdir) + 고유 레이어 주석 ──────────────
BX, BY, BW, BH = 280, 184, 228, 128
d.chip(BX + BW // 2, 152, "동일 해시 → 1벌 공유", INFO, 13)

d.tone(BX, BY, BW, BH, INFO, r=6, op="14", sw=1.2)
d.t(BX + BW // 2, BY + 28, "공유 베이스 (lowerdir)", 13, INFO, KR, "middle", 600)
d.t(BX + BW // 2, BY + 52, "sha256:91d5cf66...", 12, MUTED, MONO, "middle")
d.t(BX + BW // 2, BY + 78, "config.txt (원본)", 13, INK, KR, "middle", 600)
d.t(BX + BW // 2, BY + 104, "읽기 전용 · 불변", 13, MUTED, KR, "middle")

d.o.append(f'<rect x="{BX + BW // 2 - 122}" y="334" width="244" height="22" rx="4" '
           f'fill="{PAPER}" stroke="{MUTED}" stroke-width="0.8"/>')
d.t(BX + BW // 2, 349, "컨테이너에서 파일 삭제해도 원본 유지", 12, MUTED, KR, "middle")
d.t(BX + BW // 2, 374, "(삭제 표시 whiteout 만 기록)", 13, SOFT, KR, "middle")

# 고유 레이어 별도 저장 표시 (a1b2…, e5f6… 행방 명시)
d.box(BX, 396, BW, 56, PAPER, RULE, 1.0, 6)
d.t(BX + BW // 2, 418, "고유 레이어 (a1b2… · e5f6…)", 13, MUTED, KR, "middle", 600)
d.t(BX + BW // 2, 440, "각 이미지별 별도 저장", 13, SOFT, KR, "middle")

# 구역 1 → 구역 2 직각 합류 화살표
EL1 = 250
d.path(f"M {MX + MW + 4} {M1_Y + MH // 2} L {EL1} {M1_Y + MH // 2} L {EL1} {BY + 44} L {BX - 4} {BY + 44}",
       INFO, 1.5, m="info")
d.path(f"M {MX + MW + 4} {M2_Y + MH // 2} L {EL1} {M2_Y + MH // 2} L {EL1} {BY + 84} L {BX - 4} {BY + 84}",
       INFO, 1.5, m="info")

# ── 구역 3: 컨테이너 A (수정 · copy-up) vs 컨테이너 B (lowerdir 직독) ────
CX, CW = 628, 292

# 컨테이너 A: 쓰기 레이어(upperdir)로 copy-up (FOCAL)
CA_Y, CA_H = 140, 124
d.tone(CX, CA_Y, CW, CA_H, ACC, r=6, op="18", sw=1.4)
d.t(CX + CW // 2, CA_Y + 28, "컨테이너 A · 쓰기 레이어 (upperdir)", 13, ACC, KR, "middle", 600)
d.t(CX + CW // 2, CA_Y + 56, "config.txt (사본 수정)", 13, INK, KR, "middle", 600)
d.t(CX + CW // 2, CA_Y + 84, "수정 시 파일 복사 (copy-up)", 13, MUTED, KR, "middle")
d.t(CX + CW // 2, CA_Y + 106, "삭제 시 whiteout 표시", 13, MUTED, KR, "middle")

# 컨테이너 B: upperdir 비어 있음 + lowerdir 직독 뷰 분리 표시
CB_Y, CB_H = 292, 160
d.box(CX, CB_Y, CW, CB_H, PAPER, RULE, 1.0, 6)
d.t(CX + CW // 2, CB_Y + 24, "컨테이너 B (읽기만)", 13, OK, KR, "middle", 600)

# 상단: upperdir 비어 있음 (화살표 미경유)
d.o.append(f'<rect x="{CX + 12}" y="{CB_Y + 36}" width="{CW - 24}" height="40" rx="5" '
           f'fill="{PAPER2}" stroke="{RULE}" stroke-width="1.0" stroke-dasharray="5 3"/>')
d.t(CX + CW // 2, CB_Y + 60, "쓰기 레이어 (upperdir): 비어 있음", 13, SOFT, KR, "middle")

# 하단: lowerdir 직독 뷰 (화살표가 여기로 직접 연결)
VIEW_Y, VIEW_H = CB_Y + 88, 60
d.o.append(f'<rect x="{CX + 12}" y="{VIEW_Y}" width="{CW - 24}" height="{VIEW_H}" rx="5" '
           f'fill="{OK}14" stroke="{OK}" stroke-width="1.2" stroke-dasharray="5 3"/>')
d.t(CX + CW // 2, VIEW_Y + 24, "lowerdir 직독 뷰 (upperdir 미경유)", 13, OK, KR, "middle", 600)
d.t(CX + CW // 2, VIEW_Y + 46, "공유 베이스 원본 직접 조회", 13, MUTED, KR, "middle")

# 구역 2 → 구역 3 직각 분기 화살표 (EL2=540, 라벨 x=574 → 524..612 통로 안쪽 완전 분리)
EL2 = 540
d.path(f"M {BX + BW + 4} {BY + 44} L {EL2} {BY + 44} L {EL2} {CA_Y + CA_H // 2} L {CX - 4} {CA_Y + CA_H // 2}",
       ACC, 1.8, m="acc")
d.t(574, CA_Y + CA_H // 2 - 14, "copy-up", 12, ACC, MONO, "middle", 600)

# 컨테이너 B 화살표는 lowerdir 직독 뷰(VIEW_Y + 30)에 정확히 꽂힘
VIEW_MY = VIEW_Y + VIEW_H // 2
d.path(f"M {BX + BW + 4} {BY + 84} L {EL2} {BY + 84} L {EL2} {VIEW_MY} L {CX + 10} {VIEW_MY}",
       OK, 1.5, m="ok", dash="5 4")
d.t(574, VIEW_MY - 14, "읽기만", 13, OK, KR, "middle", 600)

d.legend(488, [
    ("manifest · 공유 베이스", INFO),
    ("수정 시 copy-up (핵심)", ACC),
    ("읽기 전용 · lowerdir 직독", OK),
])
d.save("02-01-layer-cow-flow.svg")
print("ok layer-cow-flow")
