param([switch]$DryRun)
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path -Parent $PSScriptRoot)
try {
    if ($DryRun) {
        python -B -m phase179_closeout_measurement.audit --dry-run
        if ($LASTEXITCODE -ne 0) { throw 'Closeout Measurement DryRun failed' }
    } else {
        python -B -m pytest -q -p no:cacheprovider --import-mode=importlib phase179_closeout_measurement/tests/test_audit.py
        if ($LASTEXITCODE -ne 0) { throw 'Closeout Measurement focused pytest failed' }
        python -B -m phase179_closeout_measurement.audit
        if ($LASTEXITCODE -ne 0) { throw 'Closeout Measurement failed' }
    }
} finally {
    Pop-Location
}
