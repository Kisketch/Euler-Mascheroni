# run_gates.ps1 - Gate I machine checks (Hydrogen manual route)
# Usage (from project root):  powershell -ExecutionPolicy Bypass -File .\run_gates.ps1
# Writes exit codes, tails of outputs and SHA-256 hashes to results\logs\gates_latest.log

$ErrorActionPreference = 'Continue'
$root = $PSScriptRoot
Set-Location $root
$py   = 'C:\Users\Lgnatius\AppData\Local\Python\bin\python3.14.exe'
$lean = 'C:\Users\Lgnatius\.elan\bin\lean.exe'
$logDir = Join-Path $root 'results\logs'
New-Item -ItemType Directory -Force -Path $logDir | Out-Null
$log = Join-Path $logDir 'gates_latest.log'
"# Gate run $(Get-Date -Format o)" | Out-File -FilePath $log -Encoding utf8

function Run-Step($name, $exe, $argList) {
    $start = Get-Date
    $out = & $exe @argList 2>&1 | Out-String
    $code = $LASTEXITCODE
    $secs = [math]::Round(((Get-Date) - $start).TotalSeconds, 1)
    $lines = $out -split "`n"
    $failed = ($lines | Where-Object { $_ -match '^(FAILED|ERROR) ' }) -join "`n"
    $tail = ($lines | Select-Object -Last 25) -join "`n"
    "`n## $name`nexit=$code  seconds=$secs`n### all FAILED/ERROR lines`n$failed`n### last 25 lines`n$tail" | Out-File -FilePath $log -Append -Encoding utf8
    Write-Host ("{0,-28} exit={1} ({2}s)" -f $name, $code, $secs)
}

Run-Step 'lean'                $lean @('lean\EulerApproximants.lean')
Run-Step 'run_all lean paper'  $py   @('src\run_all.py', '--only', 'lean', 'paper')
Run-Step 'gamma_approx_bench'  $py   @('src\gamma_approx_bench.py')
Run-Step 'verify_region1'      $py   @('src\verify_region1_constants.py')
Run-Step 'verify_region2'      $py   @('src\verify_region2_constants.py')
Run-Step 'verify_propB'        $py   @('src\verify_propB_uniform.py')
Run-Step 'verify_thm5_residual' $py  @('src\verify_thm5_residual.py')
Run-Step 'pytest tiers 1-4'    $py   @('-m', 'pytest', '-q', '-rf', '-p', 'no:cacheprovider', 'tests')

"`n## SHA-256" | Out-File -FilePath $log -Append -Encoding utf8
Get-FileHash -Algorithm SHA256 paper\main.tex, lean\EulerApproximants.lean, results\*.json |
    ForEach-Object { "$($_.Hash)  $([IO.Path]::GetFileName($_.Path))" } |
    Out-File -FilePath $log -Append -Encoding utf8

Write-Host "Done. Log: $log"
