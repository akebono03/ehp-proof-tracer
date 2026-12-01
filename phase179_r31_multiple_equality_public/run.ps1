param([switch]$DryRun)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Push-Location $root
try {
    $installer = Join-Path $PSScriptRoot 'changes.py'
    if ($DryRun) {
        python $installer --dry-run
        if ($LASTEXITCODE -ne 0) { throw 'R31 DryRun failed' }
        Write-Output 'PHASE179_R31_GATE=PASS_PHASE179_R31_DRYRUN'
        return
    }
    python $installer
    if ($LASTEXITCODE -ne 0) { throw 'R31 source installation failed' }
    $groups = @(
        'phase179_r31_multiple_equality_public/tests/test_public.py',
        'phase177_r6_general_suspension_public/tests/test_public.py',
        'phase169_r10d2_general_family_definition/tests/test_r10d2_general_family.py',
        'phase174_r3_r5_finite_cyclic_extension/tests/test_rule.py',
        'phase179_r13_lemma514_public_source/tests/test_public.py',
        'phase179_r29_common_direct_sum_renderer/tests/test_display.py'
    )
    foreach ($group in $groups) {
        Write-Output "PHASE179_R31_TEST_GROUP=$group"
        python -m pytest -q -s $group
        if ($LASTEXITCODE -ne 0) { throw "R31 pytest failed: $group" }
    }
    git diff --check
    if ($LASTEXITCODE -ne 0) { throw 'R31 diff check failed' }
    Write-Output 'PHASE179_R31_FULL_PYTEST=NOT_RUN'
    Write-Output 'PHASE179_R31_GATE=PASS_PHASE179_R31_MULTIPLE_EQUALITY_PUBLIC'
} finally { Pop-Location }
