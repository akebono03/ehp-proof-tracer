param([switch]$DryRun)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Push-Location $root
try {
    $installer = Join-Path $PSScriptRoot 'changes.py'
    if ($DryRun) {
        python $installer --dry-run
        if ($LASTEXITCODE -ne 0) { throw 'R32 DryRun failed' }
        Write-Output 'PHASE179_R32_GATE=PASS_PHASE179_R32_DRYRUN'
        return
    }
    python $installer
    if ($LASTEXITCODE -ne 0) { throw 'R32 installation failed' }
    $groups = @(
        'phase179_r30_stable_family_equality_audit/tests/test_audit.py',
        'phase179_r31_multiple_equality_public/tests/test_public.py',
        'phase179_r32_final_verified_proof_audit/tests/test_final_audit.py',
        'phase179_r29_common_direct_sum_renderer/tests/test_display.py'
    )
    foreach ($group in $groups) {
        Write-Output "PHASE179_R32_TEST_GROUP=$group"
        python -m pytest -q -s -p no:cacheprovider $group
        if ($LASTEXITCODE -ne 0) { throw "R32 pytest failed: $group" }
    }
    git diff --check
    if ($LASTEXITCODE -ne 0) { throw 'R32 diff check failed' }
    Write-Output 'PHASE179_R32_FULL_PYTEST=NOT_RUN'
    Write-Output 'PHASE179_R32_GATE=PASS_PHASE179_R32_FINAL_VERIFIED_PROOF_AUDIT'
} finally { Pop-Location }
