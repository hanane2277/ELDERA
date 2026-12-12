# Updates the fields, table of contents and lists of figures/tables of the built thesis in Word, saves it and exports a PDF.
# Fields that read external files (INCLUDEPICTURE, LINK, INCLUDETEXT) are skipped: Word asks before updating them.
param([string]$docx, [string]$log = "$env:TEMP\finish_thesis.log")
"start $(Get-Date -f T)" | Out-File $log
$w = New-Object -ComObject Word.Application; $w.Visible = $false; $w.DisplayAlerts = 0
try {
  $d = $w.Documents.Open($docx, $false, $false, $false); "opened $(Get-Date -f T)" | Out-File $log -Append
  foreach ($f in $d.Fields) { if (@(56, 67, 68) -notcontains $f.Type) { $f.Update() | Out-Null } }; "fields $(Get-Date -f T)" | Out-File $log -Append
  foreach ($t in $d.TablesOfContents) { [void]$t.Update() }
  foreach ($t in $d.TablesOfFigures) { [void]$t.Update() }; "lists $(Get-Date -f T)" | Out-File $log -Append
  $d.Save()
  # written under a new name first, so a PDF that is open in a viewer does not stop the export
  $pdf = $docx -replace '\.docx$', '.pdf'; $tmp = $docx -replace '\.docx$', ('-' + (Get-Date -f HHmmss) + '.pdf')
  $d.ExportAsFixedFormat($tmp, 17)
  try { Move-Item $tmp $pdf -Force -ErrorAction Stop } catch { "PDF kept as $tmp (the old PDF is open)" | Out-File $log -Append }
  "pdf $(Get-Date -f T)" | Out-File $log -Append
  $d.Close($false)
} finally { $w.Quit() }
