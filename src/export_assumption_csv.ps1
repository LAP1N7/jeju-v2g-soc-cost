# 엑셀로 다시 계산해 저장한다 (수식 값이 파일에 남게 함)
$p = (Resolve-Path "$PSScriptRoot\..\docs\B_*1214.xlsx").Path
$x = New-Object -ComObject Excel.Application; $x.DisplayAlerts = $false
$b = $x.Workbooks.Open($p); $x.CalculateFull(); $b.Save(); $b.Close($true); $x.Quit()
