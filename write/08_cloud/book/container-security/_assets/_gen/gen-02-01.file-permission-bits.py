# 타입 스펙: type-dp-security-matrix — 묶음(소유자·그룹·그 외) × 동작(r·w·x) DAC 권한 격자와 하단 소유자 setuid(s) 특수 비트 치환 행. 커넥터 없음. focal 은 소유자의 w.
# 사실 출처: 노트 §2(ls -l myapp -rwxr-xr-- 1 liz staff, 소유자·그룹·그 외 세 묶음, 쓰기는 소유자만·실행은 소유자와 staff·읽기는 모두, DAC, chmod u+s 적용 시 소유자 실행 자리 x→s 치환 및 EUID 전환)
# Layout conventions: W=920. 위쪽 9글자 띠(칸 40, stride 44, 묶음 간격 20). 행렬 라벨 x=24 w=248, 열 x=284·492·700 w=196. 행 y=240 stride 64 h=56, 특수 비트 행 y=484 h=60. 모든 좌표 4의 배수.
import sys, pathlib
ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 616


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def fit(t, size, limit):
    w = sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)
    assert w <= limit, (t, w, limit)


lead_text = "대시(-)는 꺼짐 표시이며, 파일 소유자가 접근을 정하는 이 규칙을 임의 접근 제어(DAC)라고 합니다."
fit(lead_text, 12, W - 24)

d = D(
    W, H, "MATRIX · 02-01 §2",
    "권한 아홉 글자를 세 묶음으로 읽고, setuid 비트는 소유자 실행 자리를 s로 바꿉니다",
    "myapp 파일의 권한 rwx r-x r-- 를 소유자 liz, 그룹 staff, 그 외 모두 세 행과 r·w·x 세 열로 나눈 행렬. "
    "읽기는 세 묶음 모두, 쓰기는 소유자 liz만, 실행은 소유자와 staff 그룹이 할 수 있다. "
    "하단에는 chmod u+s 적용 시 소유자(u) 묶음의 실행 비트 x가 setuid 특수 비트 s로 치환되어 실행 프로세스의 EUID가 파일 소유자로 전환되는 행을 덧붙인다.",
    lead=lead_text,
)

GROUPS = [("rwx", "소유자 liz"), ("r-x", "그룹 staff"), ("r--", "그 외 모두")]
GX = [24, 172, 320]

# ── 위쪽 띠: 아홉 글자 ────────────────────────────────────────────────────
for g, (bits, name) in enumerate(GROUPS):
    for k, ch in enumerate(bits):
        x = GX[g] + k * 44
        d.box(x, 100, 40, 40)
        d.t(x + 20, 127, ch, 17, INK if ch != "-" else SOFT, MONO, "middle", 600)
    d.line(GX[g], 152, GX[g] + 128, 152, MUTED, 1.2)
    d.line(GX[g], 148, GX[g], 152, MUTED, 1.2)
    d.line(GX[g] + 128, 148, GX[g] + 128, 152, MUTED, 1.2)
    d.t(GX[g] + 64, 172, name, 13, MUTED, KR, "middle", 600)

# 우측 메타 박스 (범례 INFO 테두리 색과 일치)
d.tone(468, 100, 428, 68, INFO, 6, "10", 1.0)
d.t(484, 126, "ls -l myapp  →  -rwxr-xr-- 1 liz staff", 12, INFO, MONO, "start", 600)
d.t(484, 152, "종류(-) 1자리 + 권한 9자리 · DAC 판정 기준", 13, MUTED, kr("종류(-) 1자리 + 권한 9자리 · DAC 판정 기준"), "start")

# ── 3 × 3 DAC 행렬 ────────────────────────────────────────────────────────
LX, LW = 24, 248
CX = [284, 492, 700]
CW = 196
d.box(LX, 196, LW, 36, "#161B22")
d.t(LX + 16, 219, "묶음 (대상)", 14, INK, KR, "start", 600)
for j, (bit, word) in enumerate((("r", "읽기"), ("w", "쓰기"), ("x", "실행"))):
    d.box(CX[j], 196, CW, 36, "#161B22")
    d.t(CX[j] + CW / 2, 219, f"{bit} {word}", 14, INK, KR, "middle", 600)

ROW_Y, ROW_S, ROW_H = 240, 64, 56
for i, (bits, name) in enumerate(GROUPS):
    y = ROW_Y + i * ROW_S
    fit(name, 14, LW - 88)
    d.box(LX, y, LW, ROW_H)
    d.t(LX + 16, y + 34, bits, 15, INK, MONO, "start", 600)
    d.t(LX + 76, y + 34, name, 14, INK, KR, "start", 600)
    for j, ch in enumerate(bits):
        x = CX[j]
        on = ch != "-"
        focal = (i == 0 and j == 1)
        if focal:
            d.o.append(f'<rect x="{x}" y="{y}" width="{CW}" height="{ROW_H}" rx="6" fill="{ACC}1F" stroke="{ACC}" stroke-width="1.6"/>')
            d.t(x + CW / 2, y + 24, "w", 15, ACC, MONO, "middle", 600)
            d.t(x + CW / 2, y + 44, "소유자 liz만 쓰기", 13, MUTED, KR, "middle")
        elif on:
            d.tone(x, y, CW, ROW_H, OK, 6, "14", 1.1)
            d.t(x + CW / 2, y + 34, ch, 16, OK, MONO, "middle", 600)
        else:
            d.box(x, y, CW, ROW_H)
            d.t(x + CW / 2, y + 34, "-", 16, SOFT, MONO, "middle")

# 허용 범위 요약 띠
SY = 432
d.line(LX, SY, 896, SY, RULE, 1.0)
d.t(LX + 16, SY + 24, "허용 범위", 13, MUTED, KR, "start", 600)
for j, (txt, c) in enumerate((("세 묶음 모두", INK), ("소유자만", ACC), ("소유자 · staff", INK))):
    d.t(CX[j] + CW / 2, SY + 24, txt, 13, c, KR, "middle", 600)

# ── 하단: 소유자(u) setuid(s) 특수 비트 치환 행 ───────────────────────────
d.line(LX, 472, 896, 472, RULE, 0.9, "4 4")
TY, TH = 484, 60
d.tone(LX, TY, LW, TH, WARN, 6, "14", 1.2)
fit("소유자 setuid (u+s)", 13, LW - 84)
fit("chmod u+s · 소유자 x→s 치환", 12, LW - 24)
d.t(LX + 16, TY + 25, "rws", 15, WARN, MONO, "start", 600)
d.t(LX + 72, TY + 25, "소유자 setuid (u+s)", 13, WARN, kr("소유자 setuid (u+s)"), "start", 600)
d.t(LX + 16, TY + 47, "chmod u+s · 소유자 x→s 치환", 12, MUTED, kr("chmod u+s · 소유자 x→s 치환"), "start")

d.box(CX[0], TY, CW, TH)
d.t(CX[0] + CW / 2, TY + 35, "r 유지", 13, MUTED, KR, "middle")

d.box(CX[1], TY, CW, TH)
d.t(CX[1] + CW / 2, TY + 35, "w 유지", 13, MUTED, KR, "middle")

d.tone(CX[2], TY, CW, TH, WARN, 6, "14", 1.2)
fit("x → s (소유자 자리)", 13, CW - 16)
fit("실행 시 EUID = 소유자", 12, CW - 16)
d.t(CX[2] + CW / 2, TY + 25, "x → s (소유자 자리)", 13, WARN, kr("x → s (소유자 자리)"), "middle", 600)
d.t(CX[2] + CW / 2, TY + 47, "실행 시 EUID = 소유자", 12, MUTED, kr("실행 시 EUID = 소유자"), "middle")

d.legend(572, [("허용 비트 (r·w·x)", OK), ("소유자만 쓰기 (핵심)", ACC), ("setuid 치환 (u+s)", WARN), ("조회 명령", INFO)])
d.o = [s.replace('font-size="11"', 'font-size="12"') for s in d.o]
d.save(str(ASSETS / "02-01.file-permission-bits.svg"))
print("ok 02-01 file-permission-bits")
