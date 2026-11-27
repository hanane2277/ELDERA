# Builds the combined FYP2 report (like the FYP1 "5 chapters+SDD+SRS+STD" file) from the finished thesis file:
# in Appendices B, C and D the sentence that points to the separate document is replaced by the whole document.
# The tables of contents of SRS/SDD/STD are made plain text first (unlink_toc.py), so they keep their own page numbers; afterwards
# only the List of Appendices of the thesis is updated (the chapters' pages do not change).
#   powershell -File combine.ps1 -thesis <ELDERA_FYP2_Thesis.docx> -docs <folder with SRS/SDD/STD v2.0> -out <combined.docx>
param([string]$thesis, [string]$docs, [string]$out, [string]$log = "$env:TEMP\combine.log")
function Log($m) { "$(Get-Date -f T) $m" | Out-File $log -Append }
"start" | Out-File $log
Copy-Item $thesis $out -Force
# the copies with plain-text tables of contents are made first by unlink_toc.py (Word hung when saving them itself)
$tmp = Join-Path $env:TEMP 'eldera_combine'
foreach ($name in 'SRS_v2.0', 'SDD_v2.0', 'STD_v2.0') { python (Join-Path $PSScriptRoot 'unlink_toc.py') (Join-Path $docs "$name.docx") (Join-Path $tmp "$name.docx") }
$w = New-Object -ComObject Word.Application
$w.Visible = $false; $w.DisplayAlerts = 0
try {
  $d = $w.Documents.Open($out); Log 'opened report'
  foreach ($name in 'SRS_v2.0', 'SDD_v2.0', 'STD_v2.0') {
    $r = $d.Content
    if (-not $r.Find.Execute("($name.pdf)")) { throw "sentence for $name not found" }
    $p = $r.Paragraphs.Item(1).Range
    $p.Text = ''
    $p.InsertBreak(2)                                  # next-page section break: the document keeps its own page setup
    $p.InsertFile((Join-Path $tmp "$name.docx"))
    Log "inserted $name"
  }
  foreach ($t in $d.TablesOfContents) {
    if ($t.Range.Fields.Item(1).Code.Text -match 'Appendix') { [void]$t.Update(); 'list of appendices updated' }
  }
  Log 'saving'; $d.Save()
  $d.SaveAs2(($out -replace '\.docx$', '.pdf'), 17)
  Log ('pages: ' + $d.ComputeStatistics(2))
  $d.Close($false)
} finally { $w.Quit() }
