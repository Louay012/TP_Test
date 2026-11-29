<#
.SYNOPSIS
    Runs the Maven test suite and prints the JaCoCo coverage of the classes
    under test (ArrayOperations and Thermostat).

.EXAMPLE
    .\coverage.ps1
#>
$ErrorActionPreference = "Stop"

Push-Location $PSScriptRoot
try {
    # Maven writes warnings to stderr; do not let PowerShell turn them into
    # terminating errors when the output is redirected.
    $previousErrorAction = $ErrorActionPreference
    try {
        $ErrorActionPreference = "Continue"
        & .\mvnw.cmd -q "-Dtest=ArrayOperationsTest,NumZeroTest,ThermostatSmtTest" clean test
        $mavenExitCode = $LASTEXITCODE
    } finally {
        $ErrorActionPreference = $previousErrorAction
    }

    if ($mavenExitCode -ne 0) {
        throw "Maven tests failed (exit code $mavenExitCode)."
    }

    $csvPath = Join-Path $PSScriptRoot "target\site\jacoco\jacoco.csv"
    if (-not (Test-Path $csvPath)) {
        throw "JaCoCo report not found: $csvPath"
    }

    $rows = Import-Csv $csvPath |
        Where-Object { $_.CLASS -in @("ArrayOperations", "Thermostat") } |
        ForEach-Object {
            $instructions = [int]$_.INSTRUCTION_COVERED + [int]$_.INSTRUCTION_MISSED
            $branches     = [int]$_.BRANCH_COVERED + [int]$_.BRANCH_MISSED
            $lines        = [int]$_.LINE_COVERED + [int]$_.LINE_MISSED

            [pscustomobject]@{
                Class        = $_.CLASS
                Instructions = "{0,3:N0}% ({1}/{2})" -f (100 * [int]$_.INSTRUCTION_COVERED / $instructions), $_.INSTRUCTION_COVERED, $instructions
                Branches     = "{0,3:N0}% ({1}/{2})" -f (100 * [int]$_.BRANCH_COVERED / $branches), $_.BRANCH_COVERED, $branches
                Lines        = "{0,3:N0}% ({1}/{2})" -f (100 * [int]$_.LINE_COVERED / $lines), $_.LINE_COVERED, $lines
            }
        }

    Write-Output ""
    Write-Output "JaCoCo coverage"
    Write-Output "---------------"
    $rows | Format-Table -AutoSize | Out-String | Write-Output
    Write-Output "HTML report: target\site\jacoco\index.html"
} finally {
    Pop-Location
}
