# Saves every .docx in a folder as PDF with Word (hidden). Only the Word process started here is closed.
param([string]$dir)
$w = New-Object -ComObject Word.Application
$w.Visible = $false; $w.DisplayAlerts = 0
try {
  Get-ChildItem -Path $dir -Filter *.docx | Where-Object { $_.Name -notlike '~$*' } | ForEach-Object {
    $d = $w.Documents.Open($_.FullName, $false, $true)
    $pdf = [IO.Path]::ChangeExtension($_.FullName, '.pdf')
    $d.SaveAs2($pdf, 17); $d.Close(0)
    "pdf $($_.Name)"
  }
} finally { $w.Quit() }
