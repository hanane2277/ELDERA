# Opens the built document in Word, updates the table of contents and page numbers, saves it, and exports a PDF.
# Word is shared with the user's own open documents, so it is closed only if nothing else is open.
param([string]$docx,[string]$pdf)
$w=New-Object -ComObject Word.Application
$w.DisplayAlerts=0
$d=$w.Documents.Open($docx)
try {
  $d.Fields.Update() | Out-Null
  foreach($t in $d.TablesOfContents){ $t.Update() }
  $d.Save()
  if($pdf){
    $tmp=Join-Path $env:TEMP ([IO.Path]::GetFileName($pdf))
    $d.ExportAsFixedFormat($tmp,17)
    Copy-Item $tmp $pdf -Force
  }
} finally {
  $d.Close()
  if($w.Documents.Count -eq 0){ $w.Quit() }
}
