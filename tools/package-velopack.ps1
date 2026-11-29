<#
.SYNOPSIS
  v0.75 段階6: FlowTrace の配布パッケージ（Velopack）を、手元のフォルダーに作る。

.DESCRIPTION
  1. dotnet publish で、.NET を同梱した FlowTrace を publish フォルダーに作る。
  2. vpk pack で、インストーラー（FlowTrace-win-Setup.exe）と、更新用のパッケージ（*.nupkg、RELEASES）を作る。

  作るのは手元の dist\velopack だけで、どこにも公開しない。アプリの自動更新も有効にしていない
  （更新の確認先とトークンの扱いを決めていないため。docs\開発の手引き.md の「5. 決めたこと」）。
  vpk はリポジトリのローカルツール（dotnet-tools.json）として入れてある。初めて使う端末では dotnet tool restore を先に動かす。

.PARAMETER Version
  パッケージの版。省略すると csproj の <Version> を使う。

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File tools\package-velopack.ps1
#>
param(
    [string]$Version = ""
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$project = Join-Path $root 'src\TestEvidenceStudio\TestEvidenceStudio.csproj'
$publishDir = Join-Path $root 'dist\velopack\publish'
$outputDir = Join-Path $root 'dist\velopack\packages'
$icon = Join-Path $root 'src\TestEvidenceStudio\flowtrace.ico'
$runtime = 'win-x64'

if (-not $Version) {
    $match = Select-String -Path $project -Pattern '<Version>([^<]+)</Version>'
    if (-not $match) { throw "csproj に <Version> がありません: $project" }
    $Version = $match.Matches[0].Groups[1].Value
}
if ($Version -notmatch '^\d+\.\d+\.\d+$') { throw "版は 0.75.0 の形で指定してください: $Version" }

Push-Location $root
try {
    Write-Host "vpk を用意します"
    dotnet tool restore
    if ($LASTEXITCODE -ne 0) { throw 'dotnet tool restore に失敗しました' }

    # 前回の publish が残っていると、消したファイルがパッケージに入ってしまうので、作り直す
    if (Test-Path $publishDir) { Remove-Item -Recurse -Force $publishDir }

    Write-Host "publish します（$runtime、.NET を同梱）"
    dotnet publish $project -c Release -r $runtime --self-contained true -o $publishDir
    if ($LASTEXITCODE -ne 0) { throw 'dotnet publish に失敗しました' }

    Write-Host "パッケージを作ります（版 $Version）"
    dotnet vpk pack --packId FlowTrace --packVersion $Version --packDir $publishDir `
        --mainExe FlowTrace.exe --packTitle FlowTrace --packAuthors KantanIntegration `
        --icon $icon --outputDir $outputDir --runtime $runtime
    if ($LASTEXITCODE -ne 0) { throw 'vpk pack に失敗しました' }

    Write-Host ""
    Write-Host "できたもの（公開はしていません）: $outputDir"
    Get-ChildItem $outputDir | Format-Table Name, Length -AutoSize
}
finally {
    Pop-Location
}
