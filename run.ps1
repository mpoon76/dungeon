$ErrorActionPreference = 'Stop'

$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Push-Location $scriptRoot

try {
    if ([string]::IsNullOrWhiteSpace($env:PYTHONPATH)) {
        $env:PYTHONPATH = 'src'
    }
    else {
        $env:PYTHONPATH = "src;$env:PYTHONPATH"
    }

    python -m dungeon.main @args
}
finally {
    Pop-Location
}
