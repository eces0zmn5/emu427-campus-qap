"""Builds Beytepe_QAP_Akis_Simulasyonu.xlsx (run after experiments 01 and 03)."""
import json, os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "experiments"))
from common import load_matrix_csv, RESULTS, DATA, ROOT
import csv
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.comments import Comment
from model import *

T30 = load_matrix_csv("beytepe_flows_30day_mean.csv")
A30 = np.array([float(r[1]) for r in list(csv.reader(open(os.path.join(DATA, "beytepe_bus_trips_30day_mean.csv"), encoding="utf-8-sig")))[1:]])
_b = json.load(open(os.path.join(RESULTS, "beytepe.json"), encoding="utf-8"))
q = {"best_layout": _b["rots"]["layout"], "fix_layout": _b["rots_fixed"]["layout"]}
n = len(NAMES); N_AGENTS = sum(g[3] for g in GROUPS)
F = "Arial"
H = Font(name=F, bold=True, color="FFFFFF"); HF = PatternFill("solid", fgColor="1F4E78")
BLUE = Font(name=F, color="0000FF"); BLK = Font(name=F); BOLD = Font(name=F, bold=True)
GREEN = Font(name=F, color="008000"); YEL = PatternFill("solid", fgColor="FFFF00")
TITLE = Font(name=F, bold=True, size=14)
TYPE_TR = {"Student": "Öğrenci", "Staff": "Personel", "Hospital": "Hastane"}
DEST_TR = [d if d not in ("DEPT", "STAY") else {"DEPT": "BÖLÜM", "STAY": "KAL"}[d] for d in DESTS]

wb = Workbook()
def hdr(ws, row, col, vals):
    for j, v in enumerate(vals):
        c = ws.cell(row, col + j, v); c.font = H; c.fill = HF; c.alignment = Alignment(horizontal="center", wrap_text=True)

# ---------------- Okuyun ----------------
ws = wb.active; ws.title = "Okuyun"
lines = [
    ("Hacettepe Beytepe Kampüsü – QAP için akış simülasyonu", TITLE),
    ("", None),
    ("Amaç: 20 kampüs biriminin aday yerlere atanmasında (QAP) kullanılacak günlük yaya akışını (f_ik) ve mesafeleri (d_jl) üretmek.", BLK),
    ("Nasıl çalışır: 'Simülasyon' sayfasında 20.000 kişinin her biri için bir günlük yolculuk zinciri RAND() ile rastgele üretilir:", BLK),
    ("   Ev (yurt veya otobüs durağı) → Sabah → Öğle → Öğleden sonra → Akşam → Ev. Ardışık iki farklı yer arası = 1 yolculuk.", BLK),
    ("'Akış (1 gün)' sayfası bu yolculukları COUNTIFS ile sayar. F9 tuşu (yeniden hesapla) yeni bir simüle gün üretir.", BLK),
    ("'Akış (30 gün ort.)' sayfası aynı modelin Python ile 30 gün tekrarlanmasının ortalamasıdır; QAP çözümünde bu matris kullanıldı.", BLK),
    ("'Yerleşim' sayfası mevcut yerleşimin ve Robust Tabu Search ile bulunan yerleşimin maliyetini formüllerle hesaplar.", BLK),
    ("", None),
    ("Renk kodu: mavi yazı = değiştirilebilir girdi (Girdiler, Birimler koordinatları), siyah = formül, yeşil = başka sayfadan bağlantı.", BLK),
    ("Sarı hücreler = temel varsayımlar (yurt oranı, yürüyüş katsayısı). Olasılık sütunlarının toplamı 1 olmalı (Girdiler satır 43 kontrol eder).", BLK),
    ("", None),
    ("Varsayımlar (grup tarafından belirlendi, gerçek veri değil):", BOLD),
    ("• Kampüs nüfusu ≈ 20.000: 15.500 öğrenci, 3.000 personel, günde 1.500 hastane kullanıcısı (Girdiler!A8).", BLK),
    ("• Öğrencilerin %25'i yurtta kalır (Parlar/Atatepe yarı yarıya); diğer herkes otobüsle gelir ve en yakın duraktan yürür.", BLK),
    ("• Koordinatlar Beytepe kampüs haritasından okundu (harita pikseli × 1,8 m). Ölçek, durağa en uzak birim ~690 m olacak şekilde seçildi. Duraklar kampüsü kuzey-güney kesen orta yol üzerinde.", BLK),
    ("• Yürüme mesafesi = 1,2 × kuş uçuşu mesafe (yollar dolambaçlı). Durak 4 (Teknokent) modele alınmadı.", BLK),
    ("• Aktivite olasılıkları (sabah dersi, öğle yemeği yeri, kütüphane, spor vb.) tahmindir; Girdiler sayfasında değiştirilebilir.", BLK),
    ("", None),
    ("Birimler: akış = yolculuk/gün (iki yön toplam), mesafe = metre, maliyet = yolculuk·metre/gün (1000'e bölünce yolculuk·km).", BLK),
]
for i, (t, f) in enumerate(lines, 1):
    c = ws.cell(i, 1, t)
    if f: c.font = f
ws.column_dimensions["A"].width = 140

# ---------------- Girdiler ----------------
gi = wb.create_sheet("Girdiler")
gi["A1"] = "Simülasyon girdileri"; gi["A1"].font = TITLE
params = [("Yurtta kalan öğrenci oranı", DORM_SHARE, "Grup varsayımı"),
          ("Yurtta kalanlardan Parlar oranı (kalan Atatepe)", PARLAR_SHARE, "Grup varsayımı"),
          ("Yürüme katsayısı (yol / kuş uçuşu)", DETOUR, "Grup varsayımı; yollar düz değil")]
for i, (lab, v, note) in enumerate(params, 3):
    gi.cell(i, 1, lab).font = BLK; c = gi.cell(i, 2, v); c.font = BLUE; c.fill = YEL
    c.number_format = "0%" if v < 1 else "0.00"; gi.cell(i, 3, note).font = Font(name=F, italic=True, color="808080")
gi["A7"] = "Nüfus grupları (her kişi bir gruba ait; kişi numarası 'Başlangıç no'ya göre gruba atanır)"; gi["A7"].font = BOLD
hdr(gi, 8, 1, ["Grup", "Tip", "Bölüm / ana birim", "Kişi sayısı", "Başlangıç no"])
for i, (g, t, d, sz) in enumerate(GROUPS):
    r = 9 + i
    gi.cell(r, 1, g).font = BLK; gi.cell(r, 2, TYPE_TR[t]).font = BLK; gi.cell(r, 3, d).font = BLK
    gi.cell(r, 4, sz).font = BLUE; gi.cell(r, 4).number_format = "#,##0"
    gi.cell(r, 5, 1 if i == 0 else f"=E{r-1}+D{r-1}").font = BLK; gi.cell(r, 5).number_format = "#,##0"
gi["A28"] = "Toplam"; gi["A28"].font = BOLD; gi["D28"] = "=SUM(D9:D27)"; gi["D28"].font = BOLD; gi["D28"].number_format = "#,##0"
gi["D29"] = f"Simülasyon sayfası {N_AGENTS:,} satırdır; toplam değişirse satır sayısını da güncelleyin.".replace(",", ".")
gi["D29"].font = Font(name=F, italic=True, color="808080")
# type order helper
gi["G8"] = "Tip sırası"; gi["G8"].font = H; gi["G8"].fill = HF
for i, t in enumerate(["Öğrenci", "Personel", "Hastane"]): gi.cell(9 + i, 7, t).font = BLK

gi["A30"] = "Aktivite olasılıkları: her zaman diliminde kişinin gideceği yer (BÖLÜM = kendi bölümü, KAL = bulunduğu yerde kalır; akşamda KAL = doğrudan eve döner)"
gi["A30"].font = BOLD
cols = [f"{TYPE_TR[t]}-{s}" for t in ("Student", "Staff", "Hospital") for s in (1, 2, 3, 4)]
hdr(gi, 31, 1, ["Hedef"] + cols)
gi.cell(31, 14, "Dilimler: 1 sabah, 2 öğle, 3 öğleden sonra, 4 akşam").font = Font(name=F, italic=True, color="808080")
keys = [(t, s) for t in ("Student", "Staff", "Hospital") for s in (1, 2, 3, 4)]
for i, d in enumerate(DEST_TR):
    r = 32 + i; gi.cell(r, 1, d).font = BLK
    for j, k in enumerate(keys):
        c = gi.cell(r, 2 + j, P[k][i]); c.font = BLUE; c.number_format = "0%"
gi["A43"] = "Toplam (=100% olmalı)"; gi["A43"].font = BOLD
for j in range(12):
    c = gi.cell(43, 2 + j, f"=SUM({L(2+j)}32:{L(2+j)}42)"); c.number_format = "0%"; c.font = BOLD
gi["A45"] = "Kümülatif alt sınırlar (formül; MATCH(RAND()) ile hedef seçmek için)"; gi["A45"].font = BOLD
hdr(gi, 46, 1, ["Hedef"] + cols)
for i, d in enumerate(DEST_TR):
    r = 47 + i; gi.cell(r, 1, f"=A{32+i}").font = BLK
    for j in range(12):
        col = L(2 + j)
        c = gi.cell(r, 2 + j, 0 if i == 0 else f"={col}{r-1}+{col}{31+i}"); c.number_format = "0.00"; c.font = BLK
gi.column_dimensions["A"].width = 42; gi.column_dimensions["C"].width = 26
for j in range(2, 14): gi.column_dimensions[L(j)].width = 12

# ---------------- Birimler ----------------
bi = wb.create_sheet("Birimler")
bi["A1"] = "Birimler ve aday yerler (her birimin bugünkü yeri = aynı numaralı aday yer)"; bi["A1"].font = TITLE
hdr(bi, 2, 1, ["No", "Birim", "Yakın durak", "x (m)", "y (m)", "En yakın durağa yürüme (m)"])
hdr(bi, 2, 9, ["Durak", "x (m)", "y (m)"])
for i, (nm, (sx, sy)) in enumerate(STOPS.items()):
    bi.cell(3 + i, 9, nm).font = BLK; bi.cell(3 + i, 10, sx).font = BLUE; bi.cell(3 + i, 11, sy).font = BLUE
for i, (nm, s, x, y) in enumerate(UNITS):
    r = 3 + i
    bi.cell(r, 1, i + 1).font = BLK; bi.cell(r, 2, nm).font = BLK; bi.cell(r, 3, f"Durak {s}").font = BLK
    bi.cell(r, 4, x).font = BLUE; bi.cell(r, 5, y).font = BLUE
    f = "=Girdiler!$B$5*MIN(" + ",".join(f"SQRT((D{r}-$J${k})^2+(E{r}-$K${k})^2)" for k in (3, 4, 5)) + ")"
    c = bi.cell(r, 6, f); c.number_format = "#,##0"; c.font = BLK
bi["A24"] = "Koordinatlar kampüs haritasından okundu (x doğu, y kuzey; orijin Durak 2; 1 piksel = 1,8 m). BAM ve MAE Salonu haritada etiketli olmadığından yaklaşık yerleştirildi."
bi["A24"].font = Font(name=F, italic=True, color="808080")
bi.column_dimensions["B"].width = 28; bi.column_dimensions["F"].width = 16; bi.column_dimensions["I"].width = 10

def matrix_sheet(title, note):
    m = wb.create_sheet(title); m["A1"] = note; m["A1"].font = BOLD
    m.cell(2, 1, "").fill = HF
    for i, nm in enumerate(NAMES):
        c = m.cell(2, 2 + i, nm); c.font = H; c.fill = HF; c.alignment = Alignment(text_rotation=90, horizontal="center")
        c = m.cell(3 + i, 1, nm); c.font = H; c.fill = HF
    m.column_dimensions["A"].width = 28; m.row_dimensions[2].height = 150
    for j in range(2, 2 + n + 3): m.column_dimensions[L(j)].width = 8
    return m

# ---------------- Mesafe ----------------
me = matrix_sheet("Mesafe", "Yürüme mesafesi d_jl (m) = yürüme katsayısı × kuş uçuşu mesafe (Birimler sayfasındaki koordinatlardan)")
for i in range(n):
    for k in range(n):
        ri, rk = 3 + i, 3 + k
        f = 0 if i == k else f"=Girdiler!$B$5*SQRT((Birimler!$D${ri}-Birimler!$D${rk})^2+(Birimler!$E${ri}-Birimler!$E${rk})^2)"
        c = me.cell(3 + i, 2 + k, f); c.number_format = "#,##0"; c.font = BLK

# ---------------- Simülasyon ----------------
si = wb.create_sheet("Simülasyon")
hdr(si, 1, 1, ["Kişi no", "Grup sırası", "Tip", "Bölüm", "Ev (başlangıç/bitiş)", "Tip ofseti",
               "Kod 1", "Yer 1 (sabah)", "Kod 2", "Yer 2 (öğle)", "Kod 3", "Yer 3 (öğleden sonra)", "Kod 4", "Yer 4 (akşam)"])
CUM = "Girdiler!$B$47:$M$57"; DL = "Girdiler!$A$47:$A$57"
for a in range(N_AGENTS):
    r = 2 + a
    si.cell(r, 1, a + 1)
    si.cell(r, 2, f"=MATCH(A{r},Girdiler!$E$9:$E$27,1)")
    si.cell(r, 3, f"=INDEX(Girdiler!$B$9:$B$27,B{r})")
    si.cell(r, 4, f"=INDEX(Girdiler!$C$9:$C$27,B{r})")
    si.cell(r, 5, f'=IF(C{r}="Öğrenci",IF(RAND()<Girdiler!$B$3,IF(RAND()<Girdiler!$B$4,"Parlar Yurdu","Atatepe Yurdu"),"OTOBÜS"),"OTOBÜS")')
    si.cell(r, 6, f"=(MATCH(C{r},Girdiler!$G$9:$G$11,0)-1)*4")
    prev = f"E{r}"
    for s in range(4):
        kc, yc = L(7 + 2 * s), L(8 + 2 * s)
        si.cell(r, 7 + 2 * s, f"=INDEX({DL},MATCH(RAND(),INDEX({CUM},0,F{r}+{s+1}),1))")
        si.cell(r, 8 + 2 * s, f'=IF({kc}{r}="BÖLÜM",D{r},IF({kc}{r}="KAL",{prev},{kc}{r}))')
        prev = f"{yc}{r}"
for j, w in enumerate([8, 8, 10, 22, 16, 8, 22, 22, 22, 22, 22, 22, 22, 22], 1): si.column_dimensions[L(j)].width = w
si.freeze_panes = "A2"

# ---------------- Akış (1 gün) ----------------
fl = matrix_sheet("Akış (1 gün)", "Bir simüle günde birimler arası yolculuk sayısı (iki yön toplam). F9 ile yeni gün üretilir.")
R = N_AGENTS + 1
cols_leg = [("E", "H"), ("H", "J"), ("J", "L"), ("L", "N"), ("N", "E")]
rng_ = lambda c: f"Simülasyon!${c}$2:${c}${R}"
for i in range(n):
    for k in range(n):
        if i == k: v = 0
        elif i < k:
            A, B = f"$A{3+i}", f"{L(2+k)}$2"
            v = "=" + "+".join(f"COUNTIFS({rng_(x)},{A},{rng_(y)},{B})+COUNTIFS({rng_(x)},{B},{rng_(y)},{A})" for x, y in cols_leg)
        else: v = f"={L(2+i)}{3+k}"
        c = fl.cell(3 + i, 2 + k, v); c.number_format = "#,##0"; c.font = BLK
bc = 2 + n + 1
c = fl.cell(2, bc, "Otobüs durağı ↔ birim yolculuğu (a_i)"); c.font = H; c.fill = HF; c.alignment = Alignment(text_rotation=90, wrap_text=True)
for i in range(n):
    A = f"$A{3+i}"
    f = f'=COUNTIFS({rng_("E")},"OTOBÜS",{rng_("H")},{A})+COUNTIFS({rng_("N")},{A},{rng_("E")},"OTOBÜS")'
    c = fl.cell(3 + i, bc, f); c.number_format = "#,##0"
fl.cell(24, 1, "Birimler arası toplam yolculuk").font = BOLD
c = fl.cell(24, 2, f"=SUM(B3:{L(1+n)}{2+n})/2"); c.number_format = "#,##0"; c.font = BOLD
fl.cell(25, 1, "Otobüs ↔ birim toplam yolculuk").font = BOLD
c = fl.cell(25, 2, f"=SUM({L(bc)}3:{L(bc)}{2+n})"); c.number_format = "#,##0"; c.font = BOLD

# ---------------- Akış (30 gün ort.) ----------------
f3 = matrix_sheet("Akış (30 gün ort.)", "Aynı modelin 30 gün tekrarı (Python Monte Carlo, tohum 1000–1029) – ortalama yolculuk/gün. QAP bu matrisle çözüldü.")
for i in range(n):
    for k in range(n):
        c = f3.cell(3 + i, 2 + k, round(float(T30[i, k]), 1)); c.number_format = "#,##0"; c.font = BLK
c = f3.cell(2, bc, "Otobüs ↔ birim (a_i)"); c.font = H; c.fill = HF; c.alignment = Alignment(text_rotation=90)
for i in range(n):
    c = f3.cell(3 + i, bc, round(float(A30[i]), 1)); c.number_format = "#,##0"
f3.cell(24, 1, "Birimler arası toplam yolculuk").font = BOLD
c = f3.cell(24, 2, f"=SUM(B3:{L(1+n)}{2+n})/2"); c.number_format = "#,##0"; c.font = BOLD
f3.cell(25, 1, "Otobüs ↔ birim toplam yolculuk").font = BOLD
c = f3.cell(25, 2, f"=SUM({L(bc)}3:{L(bc)}{2+n})"); c.number_format = "#,##0"; c.font = BOLD
f3.cell(26, 1, "30 günlük %95 güven aralığı: günde 200'den fazla yolculuk olan çiftlerde ortalamanın en fazla ±%3,3'ü.").font = Font(name=F, italic=True, color="808080")

# ---------------- Yerleşim ----------------
ye = wb.create_sheet("Yerleşim")
ye["A1"] = "Mevcut yerleşim ve Robust Tabu Search ile bulunan yerleşim"; ye["A1"].font = TITLE
ye["A2"] = "Amaç: z = Σ_{i<k} f_ik · d_{p(i)p(k)} + Σ_i a_i · s_{p(i)}   (s = yerin en yakın durağa yürüme mesafesi)"; ye["A2"].font = BLK
hdr(ye, 4, 1, ["No", "Birim", "Mevcut yer no", "Mevcut yer", "RoTS yer no", "RoTS yer (önerilen)", "RoTS (4 birim sabit) yer no", "RoTS (4 birim sabit) yer"])
opt = [NAMES.index(q["best_layout"][nm]) + 1 for nm in NAMES]
fix = [NAMES.index(q["fix_layout"][nm]) + 1 for nm in NAMES]
for i, nm in enumerate(NAMES):
    r = 5 + i
    ye.cell(r, 1, i + 1); ye.cell(r, 2, nm)
    ye.cell(r, 3, i + 1).font = BLUE; ye.cell(r, 4, f"=INDEX(Birimler!$B$3:$B$22,C{r})")
    ye.cell(r, 5, opt[i]).font = BLUE; ye.cell(r, 6, f"=INDEX(Birimler!$B$3:$B$22,E{r})")
    ye.cell(r, 7, fix[i]).font = BLUE; ye.cell(r, 8, f"=INDEX(Birimler!$B$3:$B$22,G{r})")
ye["A26"] = "Sabit tutulan birimler (taşınması zor): Beytepe Hastanesi, Stadyum, Parlar Yurdu, Atatepe Yurdu."
ye["A26"].font = Font(name=F, italic=True, color="808080")

def perm_sheet(title, col):
    m = matrix_sheet(title, f"Atamaya göre mesafe d_(p(i),p(k)) – Yerleşim!{col} sütunundaki yer numaralarıyla")
    for i in range(n):
        for k in range(n):
            c = m.cell(3 + i, 2 + k, f"=INDEX(Mesafe!$B$3:$U$22,Yerleşim!${col}${5+i},Yerleşim!${col}${5+k})")
            c.number_format = "#,##0"
        c = m.cell(3 + i, bc, f"=INDEX(Birimler!$F$3:$F$22,Yerleşim!${col}${5+i})"); c.number_format = "#,##0"
    c = m.cell(2, bc, "Durağa yürüme s_p(i)"); c.font = H; c.fill = HF; c.alignment = Alignment(text_rotation=90)
    return m
perm_sheet("Mesafe (mevcut)", "C"); perm_sheet("Mesafe (RoTS)", "E"); perm_sheet("Mesafe (RoTS sabit)", "G")

FL = "'Akış (30 gün ort.)'!$B$3:$U$22"; AV = "'Akış (30 gün ort.)'!$W$3:$W$22"
hdr(ye, 28, 1, ["Maliyet (yolculuk·km / gün)", "", "Birimler arası", "Durak erişimi", "Toplam", "Mevcuda göre değişim", "Ort. yürüme / yolculuk (m)"])
rows = [("Mevcut yerleşim", "Mesafe (mevcut)"), ("RoTS – serbest", "Mesafe (RoTS)"), ("RoTS – 4 birim sabit", "Mesafe (RoTS sabit)")]
for j, (lab, sh) in enumerate(rows):
    r = 29 + j
    ye.cell(r, 1, lab).font = BOLD
    ye.cell(r, 3, f"=SUMPRODUCT({FL},'{sh}'!$B$3:$U$22)/2/1000")
    ye.cell(r, 4, f"=SUMPRODUCT({AV},'{sh}'!$W$3:$W$22)/1000")
    ye.cell(r, 5, f"=C{r}+D{r}")
    ye.cell(r, 6, f"=E{r}/$E$29-1"); ye.cell(r, 6).number_format = "0.0%"
    ye.cell(r, 7, f"=E{r}*1000/('Akış (30 gün ort.)'!$B$24+'Akış (30 gün ort.)'!$B$25)")
    for cc in (3, 4, 5, 7): ye.cell(r, cc).number_format = "#,##0"
ye.column_dimensions["A"].width = 26; ye.column_dimensions["B"].width = 28
for c_ in "DFH": ye.column_dimensions[c_].width = 28
for c_ in "CEG": ye.column_dimensions[c_].width = 14

for s in wb.worksheets:
    for row in s.iter_rows():
        for c in row:
            if c.font is None or c.font.name != F:
                c.font = Font(name=F, bold=c.font.bold if c.font else False, color=c.font.color if c.font else None,
                              italic=c.font.italic if c.font else False, size=c.font.size if c.font else 11)
wb.save(os.path.join(ROOT, "excel", "Beytepe_QAP_Akis_Simulasyonu.xlsx"))
print("saved")
