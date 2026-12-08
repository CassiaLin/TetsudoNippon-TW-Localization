# 在本資料夾的 runtime\ 準備可攜版 Python 與套件；不安裝到系統、不改系統設定。
# 所有下載都固定版本並核對 SHA-256（見 runtime-sources.json、requirements-lock.txt）。
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$root = Split-Path -Parent $PSScriptRoot
$runtime = Join-Path $root 'runtime'
$python = Join-Path $runtime 'python.exe'
$marker = Join-Path $runtime 'ready.txt'
$owner = Join-Path $runtime 'created-by-twmod.txt'
$sourcesFile = Join-Path $PSScriptRoot 'runtime-sources.json'
$lockFile = Join-Path $PSScriptRoot 'requirements-lock.txt'
# 直接用 .NET 計算雜湊：部分環境的 Windows PowerShell 找不到 Get-FileHash
function Get-Sha256($path) {
    $stream = [IO.File]::OpenRead($path)
    try { -join ([Security.Cryptography.SHA256]::Create().ComputeHash($stream) | ForEach-Object { $_.ToString('x2') }) }
    finally { $stream.Dispose() }
}

$stamp = (Get-Sha256 $sourcesFile) + (Get-Sha256 $lockFile)

if ((Test-Path -LiteralPath $marker) -and (Get-Content -LiteralPath $marker -Raw).Trim() -eq $stamp) { exit 0 }

function Get-Verified($source, $target) {
    Invoke-WebRequest -Uri $source.url -OutFile $target -UseBasicParsing
    $actual = Get-Sha256 $target
    if ($actual -ne $source.sha256) { throw "下載檔案雜湊不符：$($source.url)" }
}

try {
    Write-Host '首次執行：準備可攜版 Python（約需下載 40 MB，請保持網路連線）...'
    if (Test-Path -LiteralPath $runtime) {
        # 只刪除本腳本自己建立的資料夾
        if (-not (Test-Path -LiteralPath $owner)) { throw "已存在非本工具建立的 runtime 資料夾，請先移開：$runtime" }
        Remove-Item -LiteralPath $runtime -Recurse -Force
    }
    $download = Join-Path $runtime 'download'
    $packages = Join-Path $runtime 'Lib\site-packages'
    New-Item -ItemType Directory -Force $download, $packages | Out-Null
    Set-Content -LiteralPath $owner -Value 'twmod portable runtime'
    $sources = Get-Content -LiteralPath $sourcesFile -Raw | ConvertFrom-Json
    Add-Type -AssemblyName System.IO.Compression.FileSystem

    Write-Host '  [1/3] Python'
    $zip = Join-Path $download 'python.zip'
    Get-Verified $sources.python $zip
    [IO.Compression.ZipFile]::ExtractToDirectory($zip, (Join-Path $download 'python'))
    Copy-Item -Path (Join-Path $download 'python\*') -Destination $runtime -Recurse -Force
    # 不載入 site，避免混入使用者電腦上其他 Python 的套件
    Set-Content -LiteralPath (Join-Path $runtime 'python312._pth') -Encoding ascii -Value 'python312.zip', '.', 'Lib\site-packages'

    Write-Host '  [2/3] 套件'
    $wheel = Join-Path $download 'pip.zip'
    Get-Verified $sources.pip $wheel
    [IO.Compression.ZipFile]::ExtractToDirectory($wheel, $packages)
    & $python -m pip --isolated install --require-hashes --no-deps --only-binary=:all: --no-cache-dir `
        --no-warn-script-location --disable-pip-version-check --quiet -r $lockFile
    if ($LASTEXITCODE -ne 0) { throw '套件安裝失敗' }

    Write-Host '  [3/3] 檢查'
    $sdist = Join-Path $download 'tpk_ar.tar.gz'
    Get-Verified $sources.tpk_ar $sdist
    & (Join-Path $env:SystemRoot 'System32\tar.exe') -xzf $sdist -C $download
    if ($LASTEXITCODE -ne 0) { throw '解壓縮 tpk_ar 失敗' }
    $unpacked = Get-ChildItem -LiteralPath $download -Directory -Filter 'tpk_ar-*' | Select-Object -First 1
    Copy-Item -LiteralPath (Join-Path $unpacked.FullName 'tpk_ar') -Destination $packages -Recurse
    Copy-Item -LiteralPath (Join-Path $unpacked.FullName 'LICENSE') -Destination (Join-Path $packages 'tpk_ar\LICENSE')
    & $python -c "import UnityPy, TypeTreeGeneratorAPI, fontTools, PIL; from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator; TypeTreeGenerator('2022.3.62f2', 'AssetStudio')"
    if ($LASTEXITCODE -ne 0) { throw '套件載入檢查失敗' }

    Remove-Item -LiteralPath $download -Recurse -Force
    Set-Content -LiteralPath $marker -Value $stamp
    Write-Host '準備完成。'
    exit 0
}
catch {
    Write-Host "準備失敗：$($_.Exception.Message)"
    exit 1
}
