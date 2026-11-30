# Convert a .docx resume to PDF using Microsoft Word.
#
# Usage:
#   powershell -File to_pdf.ps1 -Docx "C:\path\Resume.docx"
#
# Optional: -OutDir to override the output directory (defaults to the docx folder).
#
# TWO TRAPS THIS SCRIPT EXISTS TO AVOID:
#
# 1. Word registers itself in the Running Object Table. If a Word window is
#    already open, `New-Object -ComObject Word.Application` ATTACHES to that
#    running instance instead of starting a private one. Consequences:
#      - Quit() would close the USER's Word session. So: always look for an
#        existing instance FIRST and never Quit() one we did not create.
#      - Opening the source .docx attaches it to the user's session and
#        SaveAs2 re-points the document at the .pdf, leaving a lock file
#        (~$name.docx) behind. So: convert a COPY and never open the original.
#
# 2. ExportAsFixedFormat and ComputeStatistics both drive Word's print
#    pipeline, which can stall indefinitely on some machine/printer setups.
#    SaveAs2 with wdFormatPDF (17) writes the PDF directly and does not depend
#    on that pipeline.
#
# Exit codes: 0 ok | 2 bad input | 3 Word unavailable | 4 conversion failed

param(
    [Parameter(Mandatory = $true)][string]$Docx,
    [string]$OutDir
)

$ErrorActionPreference = 'Stop'

if (-not (Test-Path $Docx)) {
    Write-Error "File not found: $Docx"
    exit 2
}

$docxFull = (Resolve-Path $Docx).Path
if (-not $OutDir) {
    $OutDir = Split-Path $docxFull -Parent
}
if (-not (Test-Path $OutDir)) {
    New-Item -ItemType Directory -Path $OutDir -Force | Out-Null
}
$OutDir = (Resolve-Path $OutDir).Path
$pdfPath = Join-Path $OutDir ([System.IO.Path]::GetFileNameWithoutExtension($docxFull) + '.pdf')

$word = $null
$doc = $null
$weStartedWord = $false
$tmpDocx = Join-Path $OutDir ("__pdf_conv_" + [System.IO.Path]::GetFileName($docxFull))

try {
    # --- Attach to an existing Word if there is one; never Quit() that one ---
    try {
        $word = [System.Runtime.InteropServices.Marshal]::GetActiveObject('Word.Application')
    } catch {
        $word = New-Object -ComObject Word.Application
        $weStartedWord = $true
    }

    $word.Visible = $false
    $word.DisplayAlerts = 0

    # --- Work on a COPY so the original is never opened (no lock file) -------
    Copy-Item $docxFull $tmpDocx -Force

    $doc = $word.Documents.Open($tmpDocx, [ref]$false, [ref]$true)

    # wdFormatPDF = 17
    $doc.SaveAs2($pdfPath, 17)

    $doc.Close([ref]$false)
    $doc = $null

    if (-not (Test-Path $pdfPath)) {
        Write-Error "PDF was not produced: $pdfPath"
        exit 4
    }

    Write-Output "wrote: $pdfPath"
    exit 0
}
catch {
    Write-Error $_.Exception.Message
    exit 4
}
finally {
    if ($doc) { try { $doc.Close([ref]$false) } catch {} }
    if ($word -and $weStartedWord) { try { $word.Quit() } catch {} }
    if ($word) {
        try { [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null } catch {}
    }
    if (Test-Path $tmpDocx) { Remove-Item $tmpDocx -Force -ErrorAction SilentlyContinue }
    [GC]::Collect()
}
