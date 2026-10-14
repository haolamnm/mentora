# PowerShell script to transform Markdown files to PDF using uv and reportlab
$ErrorActionPreference = "Stop"

$RootDir = Split-Path -Parent $PSScriptRoot
Write-Host "Building documentation in: $RootDir"

uv run --with reportlab python "$RootDir/scripts/md2pdf.py"
Write-Host "All PDFs generated successfully."
