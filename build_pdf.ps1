param(
    [Parameter(Mandatory = $true)][string]$Docx,
    [Parameter(Mandatory = $true)][string]$Pdf
)

$ErrorActionPreference = "Stop"

$docxFull = (Resolve-Path $Docx).Path
$pdfFull = [System.IO.Path]::GetFullPath($Pdf)

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$doc = $null

try {
    $doc = $word.Documents.Open($docxFull, $false, $false)
    $pages = $doc.ComputeStatistics(2)          # wdStatisticPages
    # ExportAsFixedFormat(OutputFileName, ExportFormat) - 17 = wdExportFormatPDF
    $doc.ExportAsFixedFormat($pdfFull, 17)
    Write-Output "PAGES=$pages"
}
finally {
    if ($doc -ne $null) { $doc.Close(0) | Out-Null }
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
