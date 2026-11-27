# Builds the combined FYP2 report (like the FYP1 "5 chapters+SDD+SRS+STD" file) from the finished thesis file:
# in Appendices B, C and D the sentence that points to the separate document is replaced by the whole document.
# The tables of contents of SRS/SDD/STD are made plain text first, so they keep their own page numbers; afterwards
# only the List of Appendices of the thesis is updated (the chapters' pages do not change).
#   powershell -File combine.ps1 -thesis <ELDERA_FYP2_Thesis.docx> -docs <folder with SRS/SDD/STD v2.0> -out <combined.docx>
param([string]$thesis, [string]$docs, [string]$out)
Copy-Item $thesis $out -Force
$tmp = Join-Path $env:TEMP 'eldera_combine'
New-Item -ItemType Directory -Force $tmp | Out-Null
$w = New-Object -ComObject Word.Application
$w.Visible = $false; $w.DisplayAlerts = 0
try {
  foreach ($name in 'SRS_v2.0', 'SDD_v2.0', 'STD_v2.0') {
    $s = $w.Documents.Open((Join-Path $docs "$name.docx"), $false, $true)
    foreach ($t in $s.TablesOfContents) { [void]$t.Range.Fields.Unlink() }
    $s.SaveAs2((Join-Path $tmp "$name.docx"), 16); $s.Close($false)
  }
  $d = $w.Documents.Open($out)
  foreach ($name in 'SRS_v2.0', 'SDD_v2.0', 'STD_v2.0') {
    $r = $d.Content
    if (-not $r.Find.Execute("($name.pdf)")) { throw "sentence for $name not found" }
    $p = $r.Paragraphs.Item(1).Range
    $p.Text = ''
    $p.InsertBreak(2)                                  # next-page section break: the document keeps its own page setup
    $p.InsertFile((Join-Path $tmp "$name.docx"))
    "inserted $name"
  }
  foreach ($t in $d.TablesOfContents) {
    if ($t.Range.Fields.Item(1).Code.Text -match 'Appendix') { [void]$t.Update(); 'list of appendices updated' }
  }
  $d.Save()
  $d.SaveAs2(($out -replace '\.docx$', '.pdf'), 17)
  "pages: " + $d.ComputeStatistics(2)
  $d.Close($false)
} finally { $w.Quit() }
