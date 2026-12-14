"""가정표 엑셀을 다시 계산한 뒤: 수식 오류 검사 → 예시자료/4_비용가정.csv 내보내기 → 작성자·PC 경로 지우기"""
import csv, os, pathlib, re, zipfile
import openpyxl
R = pathlib.Path(__file__).resolve().parent.parent; P = R / "docs/B_비용가정표_1214.xlsx"
wb, wf = openpyxl.load_workbook(P, data_only=True), openpyxl.load_workbook(P)
bad = [(s.title, c.coordinate, wb[s.title][c.coordinate].value) for s in wf for r in s for c in r if isinstance(c.value, str) and c.value.startswith("=") and (wb[s.title][c.coordinate].value is None or str(wb[s.title][c.coordinate].value).startswith("#"))]
print("수식 오류:", bad); assert not bad
with open(R / "tool/예시자료/4_비용가정.csv", "w", encoding="utf-8-sig", newline="") as f:
    o = csv.writer(f)
    for r in wb["가정표"].iter_rows(min_row=4, max_col=8, values_only=True):
        if r[0]: o.writerow([("" if v is None else round(v, 8) if isinstance(v, float) else str(v).replace("\n", " ")) for v in r])
q = str(P) + ".tmp"
with zipfile.ZipFile(P) as a, zipfile.ZipFile(q, "w", zipfile.ZIP_DEFLATED) as b:
    for i in a.infolist():
        d = a.read(i)
        if i.filename == "docProps/core.xml": d = re.sub(rb"<cp:lastModifiedBy>.*?</cp:lastModifiedBy>", b"<cp:lastModifiedBy></cp:lastModifiedBy>", d)
        if i.filename == "xl/workbook.xml": d = re.sub(rb"<mc:AlternateContent.*?</mc:AlternateContent>", b"", d, flags=re.S)
        b.writestr(i.filename, d)
os.replace(q, P)
w = openpyxl.load_workbook(P, data_only=True); g, k, m = w["가정표"], w["계산 과정"], w["열화 모델"]
print("c_deg 저·기준·고", [round(g[c].value, 2) for c in ("B12", "C12", "D12")], "계산 과정", round(k["C19"].value, 2)); assert abs(k["C19"].value - g["C12"].value) < 1e-6
for r in k.iter_rows(min_row=6, max_row=19, max_col=3, values_only=True): print(r)
for r in k.iter_rows(min_row=36, max_row=43, max_col=8, values_only=True): print(r)
print([m[f"C{i}"].value for i in range(6, 10)], m["B12"].value, m["B13"].value)
