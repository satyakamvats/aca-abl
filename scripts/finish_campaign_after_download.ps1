$ErrorActionPreference = 'Stop'
$root = 'D:\ACA-P09'
$traceDir = Join-Path $root 'external\ChampSim\traces\gtrace_v2\yankee'
$logPath = Join-Path $root 'results\finish_campaign_after_download.log'

function Write-Log([string]$Message) {
    $line = "$(Get-Date -Format s) $Message"
    Add-Content -LiteralPath $logPath -Value $line
}

function Assemble([string]$Name, [long]$Expected, [int]$Count) {
    $target = Join-Path $traceDir $Name
    $parts = 0..($Count - 1) | ForEach-Object { Join-Path $traceDir ($Name + '.part' + $_) }
    while ($true) {
        $ready = $true
        foreach ($part in $parts) {
            if (-not (Test-Path -LiteralPath $part) -or ((Get-Item -LiteralPath $part).Length -le 0)) { $ready = $false; break }
        }
        if ($ready) {
            $lengths = $parts | ForEach-Object { (Get-Item -LiteralPath $_).Length }
            if (($lengths | Measure-Object -Sum).Sum -ge $Expected) {
                break
            }
        }
        Write-Log "Waiting for $Name parts: $(([long](($parts | Where-Object { Test-Path -LiteralPath $_ } | ForEach-Object { (Get-Item -LiteralPath $_).Length } | Measure-Object -Sum).Sum))) / $Expected"
        Start-Sleep -Seconds 30
    }
    if (Test-Path -LiteralPath $target) { Remove-Item -LiteralPath $target -Force }
    $copyCommand = '/c copy /b ' + (($parts | ForEach-Object { '"' + $_ + '"' }) -join '+') + ' "' + $target + '"'
    & cmd.exe $copyCommand | Out-Null
    if ((Get-Item -LiteralPath $target).Length -ne $Expected) { throw "Unexpected assembled size for $Name" }
    Write-Log "Assembled and size-verified $Name ($Expected bytes)"
}

New-Item -ItemType Directory -Force -Path (Split-Path -Parent $logPath) | Out-Null
Write-Log 'Replacement download worker started.'
Assemble 'yankee_0005.champsim.gz' 2444108700 4
Assemble 'yankee_0010.champsim.gz' 2270969376 4
Assemble 'yankee_0003.champsim.gz' 2714583884 4

$bash = 'D:\msys64\usr\bin\bash.exe'
$env:MSYSTEM = 'UCRT64'
$env:PATH = '/ucrt64/bin:/usr/bin;' + $env:PATH
$campaign = "cd /d/ACA-P09 && export MSYSTEM=UCRT64 && export PATH=/ucrt64/bin:/usr/bin:`$PATH && export WARMUP_INSTRUCTIONS=1000000 && export SIMULATION_INSTRUCTIONS=5000000 && export PARALLEL_JOBS=2 && export TRACE_WORKERS=2 && export PREFETCH_MODE=no && export RESUME_RUNS=1 && export SKIP_BUILD=1 && bash scripts/run_full_campaign.sh"
Write-Log 'Starting resumed 448-run campaign.'
& $bash -lc $campaign *>> $logPath
if ($LASTEXITCODE -ne 0) { throw "Campaign failed with exit code $LASTEXITCODE" }
Write-Log 'Campaign completed successfully.'
