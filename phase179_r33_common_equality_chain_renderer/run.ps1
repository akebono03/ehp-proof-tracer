param([switch]$DryRun)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Push-Location $root
try {
    $installer = Join-Path $PSScriptRoot 'changes.py'
    if ($DryRun) {
        python $installer --dry-run
        if ($LASTEXITCODE -ne 0) { throw 'R33 DryRun failed' }
        Write-Output 'PHASE179_R33_GATE=PASS_PHASE179_R33_DRYRUN'
        return
    }
    python $installer
    if ($LASTEXITCODE -ne 0) { throw 'R33 installation failed' }
    $groups = @(
        'phase179_r33_common_equality_chain_renderer/tests/test_display.py',
        'phase174_r3_r6_r3_common_narrative/tests/test_projection.py',
        'phase179_r29_common_direct_sum_renderer/tests/test_display.py',
        'phase179_r32_final_verified_proof_audit/tests/test_final_audit.py'
    )
    foreach ($group in $groups) {
        Write-Output "PHASE179_R33_TEST_GROUP=$group"
        python -m pytest -q -s -p no:cacheprovider $group
        if ($LASTEXITCODE -ne 0) { throw "R33 pytest failed: $group" }
    }
    git diff --check
    if ($LASTEXITCODE -ne 0) { throw 'R33 diff check failed' }
    Write-Output 'PHASE179_R33_FULL_PYTEST=NOT_RUN'
    Write-Output 'PHASE179_R33_GATE=PASS_PHASE179_R33_COMMON_EQUALITY_CHAIN_RENDERER'
} finally { Pop-Location }
