
$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot

$BaseUrl = "http://127.0.0.1:8000"
$ServerProcess = $null

try {
    # Check whether the API is already running
    try {
        Invoke-RestMethod -Uri "$BaseUrl/health" -TimeoutSec 2 | Out-Null
        Write-Host "Using the existing VoiceGuard server."
    }
    catch {
        Write-Host "Starting VoiceGuard API..."

        $ServerProcess = Start-Process `
            -FilePath "python" `
            -ArgumentList "-m uvicorn src.main:app --host 127.0.0.1 --port 8000" `
            -WorkingDirectory $ProjectRoot `
            -PassThru `
            -WindowStyle Hidden

        $Healthy = $false

        for ($i = 0; $i -lt 30; $i++) {
            Start-Sleep -Seconds 1

            try {
                Invoke-RestMethod -Uri "$BaseUrl/health" -TimeoutSec 2 | Out-Null
                $Healthy = $true
                break
            }
            catch {
                if ($ServerProcess.HasExited) {
                    throw "The API server stopped unexpectedly."
                }
            }
        }

        if (-not $Healthy) {
            throw "VoiceGuard API did not become healthy within 30 seconds."
        }
    }

    Write-Host "`nSubmitting sample call..."

    $SamplePath = "$ProjectRoot\sample_call.json"
    $DemoCall = Get-Content $SamplePath -Raw | ConvertFrom-Json
    $DemoCall.call_id = [guid]::NewGuid().ToString()
    $DemoJson = $DemoCall | ConvertTo-Json -Depth 10
    $DemoJson | Set-Content "$ProjectRoot\demo_call.json" -Encoding utf8
    $Submission = Invoke-RestMethod `
        -Uri "$BaseUrl/v1/calls" `
        -Method Post `
        -ContentType "application/json" `
        -InFile "$ProjectRoot\demo_call.json"

    Write-Host "`nSubmission result:"
    $Submission | ConvertTo-Json -Depth 5

    $CallId = $DemoCall.call_id

    Write-Host "`nRetrieving safety findings..."

    $Findings = Invoke-RestMethod `
        -Uri "$BaseUrl/v1/calls/$CallId/findings" `
        -Method Get

    $Findings | ConvertTo-Json -Depth 8

    Write-Host "`nVoiceGuard demonstration completed."
}

finally {
    $DemoCallPath = Join-Path $ProjectRoot "demo_call.json"

    if (Test-Path $DemoCallPath) {
        Remove-Item $DemoCallPath -Force
        Write-Host "Generated demo file cleaned up."
    }

    if ($null -ne $ServerProcess -and -not $ServerProcess.HasExited) {
        Stop-Process -Id $ServerProcess.Id
        Write-Host "Demo server stopped."
    }
}

