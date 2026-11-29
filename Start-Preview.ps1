$siteDirectory = Join-Path $PSScriptRoot 'site'
Write-Host 'Portfolio preview: http://127.0.0.1:4173/'
Write-Host 'Press Ctrl+C to stop.'
python -m http.server 4173 --bind 127.0.0.1 --directory $siteDirectory
