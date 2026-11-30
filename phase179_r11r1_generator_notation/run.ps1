param([switch]$DryRun)
$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONUTF8 = '1'
$Package = 'phase179_r11r1_generator_notation'
$Runner = 'phase176_r3r46r1_prior_group_availability.pytest_runner'
function Invoke-PythonChecked {
    & python -B @args
    if ($LASTEXITCODE -ne 0) { throw "Python failed ($LASTEXITCODE): $args" }
}
$AuditRoot = $env:LOCALAPPDATA
if (-not $AuditRoot) { $AuditRoot = [System.IO.Path]::GetTempPath() }
$Folder = Join-Path $AuditRoot 'EHPProofTracerAudit\phase179_r11r1_generator_notation'
$Before = Join-Path $Folder 'before.json'
Invoke-PythonChecked -m "$Package.recover" --dry-run --folder $Folder
Invoke-PythonChecked -m $Runner --check-only
Invoke-PythonChecked -m "$Package.historical_replay" --dry-run --folder $Folder
Invoke-PythonChecked -m "$Package.semantic_pytest_runner" --check-only
Write-Output 'PHASE179_R11R1R3_GATE=PASS_DRYRUN'
if ($DryRun) { Write-Output '(END)'; exit 0 }
$BaselineHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $Before).Hash
Invoke-PythonChecked -m "$Package.recover" --folder $Folder
Invoke-PythonChecked -m "$Package.apply" --dry-run
$Tests = @(
    "$Package/tests/test_generator_notation.py",
    "$Package/tests/test_historical_replay.py",
    "$Package/tests/test_semantic_pytest_runner.py",
    'phase176_r3r47_finite_cyclic_kernel_frontier/tests/test_frontier.py',
    'phase176_r3r53_common_kernel_renderer/tests/test_common_kernel.py',
    'phase176_r3r52_complete_renderer_boundary/tests/test_boundary.py',
    'phase168_r3_27_typed_projection/tests/test_phase168_r3_27_typed_projection.py',
    'phase176_r3r53r1_historical_kernel_test/tests/test_patch.py',
    'phase176_r3r58_finite_cyclic_lift_display_isolated/tests/test_projection.py'
)
foreach ($Test in $Tests) {
    Write-Output "PHASE179_R11R1R3_CURRENT_TEST_GROUP=$Test"
    Invoke-PythonChecked -m $Runner $Test
}
Write-Output "PHASE179_R11R1R3_CURRENT_TEST_GROUP=phase165_r12_r34_r2_semantic_narrative/test_r12_r34_r2.py"
Invoke-PythonChecked -m "$Package.semantic_pytest_runner"
Write-Output "PHASE179_R11R1R3_SEMANTIC_TESTS=PASS"
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $Before).Hash -ne $BaselineHash) {
    throw 'Original R11R1 baseline changed'
}
Invoke-PythonChecked -m "$Package.audit" --stage after --folder $Folder
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $Before).Hash -ne $BaselineHash) {
    throw 'Original R11R1 baseline changed during final audit'
}
Invoke-PythonChecked -m "$Package.historical_replay" --folder $Folder
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $Before).Hash -ne $BaselineHash) {
    throw 'Original R11R1 baseline changed during replay'
}
& git diff --check
if ($LASTEXITCODE -ne 0) { throw 'git diff --check failed' }
Write-Output 'PHASE179_R11R1R2_ORIGINAL_BASELINE_HASH=UNCHANGED'
Write-Output 'PHASE179_R11R1R2_FULL_PYTEST=NOT_RUN'
Write-Output 'PHASE179_R11R1R3_GATE=PASS_GENERATOR_NOTATION_WITH_HISTORICAL_BASELINE_EQUIVALENCE'
Write-Output "PHASE179_R11R1R2_REPORT=$Folder"
Write-Output '(END)'
