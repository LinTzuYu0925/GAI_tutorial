param([string]$In, [string]$Out)
$pp = New-Object -ComObject PowerPoint.Application
$p = $pp.Presentations.Open((Resolve-Path $In).Path, $true, $false, $false)
$p.SaveAs($Out, 32)   # ppSaveAsPDF
$p.Close(); $pp.Quit()
