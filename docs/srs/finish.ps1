# Opens the built SRS in Word, updates the table of contents and page numbers, saves it, and exports a PDF.
param([string]$docx,[string]$pdf)
$w=New-Object -ComObject Word.Application; $w.Visible=$false; $w.DisplayAlerts=0
$d=$w.Documents.Open($docx)
$d.Fields.Update() | Out-Null
foreach($t in $d.TablesOfContents){ $t.Update() }
$d.Save()
if($pdf){ $d.ExportAsFixedFormat($pdf,17) }
$d.Close(); $w.Quit()
