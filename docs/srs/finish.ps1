# Opens a built document in Word, updates the table of contents and page numbers, saves it, and exports a PDF.
# The PDF is written under a new name first, so a PDF that is open in a viewer does not stop the export.
param([string]$docx,[string]$log = "$env:TEMP\finish.log")
"start $(Get-Date -f T)" | Out-File $log
$w=New-Object -ComObject Word.Application
$w.DisplayAlerts=0
try {
  $d=$w.Documents.Open($docx, $false, $false, $false); "opened $(Get-Date -f T)" | Out-File $log -Append
  foreach($i in 0..3){ $s=$d.Styles.Item(-20 - $i); $s.Font.Name='Arial' }
  # Word (Dec 2026) asks before updating fields that read external files (INCLUDEPICTURE 67, LINK 56, INCLUDETEXT 68),
  # which blocks a hidden Word; those fields are left as they are and every other field is updated.
  foreach($f in $d.Fields){ if (@(56, 67, 68) -notcontains $f.Type) { $f.Update() | Out-Null } }
  foreach($t in $d.TablesOfContents){ $t.Update() }; "toc $(Get-Date -f T)" | Out-File $log -Append
  $d.Save()
  $pdf = $docx -replace '\.docx$','.pdf'
  $tmp = $docx -replace '\.docx$', ('-' + (Get-Date -f HHmmss) + '.pdf')
  $d.ExportAsFixedFormat($tmp,17); "pdf $(Get-Date -f T)" | Out-File $log -Append
  $d.Close()
  Move-Item $tmp $pdf -Force
} finally {
  $w.Quit()
}
"done $(Get-Date -f T)" | Out-File $log -Append
