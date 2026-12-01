param(
    [switch]$DryRun,
    [string]$MeasurementReport = "$env:LOCALAPPDATA\EHPProofTracerAudit\phase179_closeout_measurement\attempt_y9emjbxq\report.json"
)
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path -Parent $PSScriptRoot)
try {
    $scriptArgs = @('--measurement-report', $MeasurementReport)
    if ($DryRun) { $scriptArgs += '--dry-run' }
    python -B -m phase179_closeout_final.finalize @scriptArgs
    if ($LASTEXITCODE -ne 0) { throw 'Phase179 Closeout Final failed' }
} finally {
    Pop-Location
}
