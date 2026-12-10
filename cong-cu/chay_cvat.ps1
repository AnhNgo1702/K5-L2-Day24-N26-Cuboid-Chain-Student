<#
Nhóm N26 · Day 24 · Tạo task CVAT, nạp pre-label và xuất snapshot cho MỘT phần việc.

Chạy trong PowerShell, đứng ở gốc repo Day 24:

  # Bước 1 (tác giả, một lần): tạo task 6 frame, nạp pre-label, xuất r0
  powershell -ExecutionPolicy Bypass -File cong-cu\chay_cvat.ps1 -Lat L4 -Buoc tao

  # Sau mỗi lượt (lưu trong CVAT xong, TRƯỚC khi chuyền máy): xuất snapshot
  powershell -ExecutionPolicy Bypass -File cong-cu\chay_cvat.ps1 -Lat L4 -Buoc xuat -Ten r1_L4_T
  powershell -ExecutionPolicy Bypass -File cong-cu\chay_cvat.ps1 -Lat L4 -Buoc xuat -Ten r1_L4_K1
  powershell -ExecutionPolicy Bypass -File cong-cu\chay_cvat.ps1 -Lat L4 -Buoc xuat -Ten r1_L4_K2

Mật khẩu CVAT được hỏi khi chạy, chỉ giữ trong tiến trình này, không ghi ra tệp.
Task ID được nhớ trong local\task_<Lat>.txt (local\ đã nằm trong .gitignore).
Máy đang chạy CVAT 2.81.1 nên cần SDK cùng nhánh: python -m pip install "cvat-sdk==2.81.0".
#>
param(
    [Parameter(Mandatory = $true)][ValidatePattern('^L[1-5]$')][string]$Lat,
    [Parameter(Mandatory = $true)][ValidateSet('tao', 'xuat')][string]$Buoc,
    [string]$Ten,
    [string]$User,
    [string]$CvatHost = 'http://localhost:8080',
    [string]$Day14 = 'V:\VinUni\K5-Day14',
    [string]$DataVF = (Join-Path (Get-Location) 'Data-VF'),
    [string]$Nhom = 'N26'
)
$ErrorActionPreference = 'Stop'
# Python in tiếng Việt qua pipe sẽ lỗi 'charmap' trên Windows nếu không ép UTF-8
$env:PYTHONIOENCODING = 'utf-8'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$repo = Get-Location
if (-not (Test-Path (Join-Path $repo 'ket-qua\schedule.csv'))) { throw 'Hãy đứng ở gốc repo Day 24 (cần ket-qua\schedule.csv).' }
$taskFile = Join-Path $repo "local\task_$Lat.txt"
$snapDir = Join-Path $repo 'ket-qua\snapshots'
New-Item -ItemType Directory -Force $snapDir | Out-Null

if (-not $User) { $User = Read-Host 'Tên đăng nhập CVAT' }
$secure = Read-Host "Mật khẩu CVAT cho $User" -AsSecureString
$env:CVAT_PASSWORD = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure))

function Invoke-Py([string[]]$PyArgs) {
    # PowerShell 5.1 coi mọi dòng stderr là lỗi; checks.py in số liệu tóm tắt ra stderr nên tạm nới
    $prev = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try { $out = & python @PyArgs 2>&1 | ForEach-Object { "$_" } } finally { $ErrorActionPreference = $prev }
    $out | ForEach-Object { Write-Host $_ }
    if ($LASTEXITCODE -ne 0) { throw "Lệnh lỗi (mã $LASTEXITCODE): python $($PyArgs -join ' ')" }
    return $out
}

try {
    if ($Buoc -eq 'tao') {
        $frames = Join-Path $repo "local\frames_$Lat.txt"
        $pre = Join-Path $repo "local\pre_$Lat.csv"
        foreach ($p in $frames, $pre) { if (-not (Test-Path $p)) { throw "Thiếu $p" } }
        Write-Host "== 1/3 Tạo task CVAT 3D cho $Lat ($(((Get-Content $frames) -join ' ')))"
        Push-Location $Day14
        try {
            $out = Invoke-Py @('scripts/vf_cvat.py', 'prelabel', '--student', "DAY24-$Nhom-$Lat", '--task', 'A',
                '--data', $DataVF, '--frames', $frames, '--host', $CvatHost, '--user', $User)
        } finally { Pop-Location }
        $m = [regex]::Match(($out -join "`n"), '/tasks/(\d+)')
        if (-not $m.Success) { throw 'Không đọc được task ID trong kết quả.' }
        $taskId = $m.Groups[1].Value
        Set-Content -Path $taskFile -Value $taskId -Encoding ascii
        Write-Host "Task ID = $taskId (đã ghi vào $taskFile). Ghi số này vào TEAM/session."

        Write-Host "== 2/3 Nạp pre-label $pre"
        Invoke-Py @('scripts/prelabel.py', 'push', $pre, '--host', $CvatHost, '--user', $User, '--task', $taskId) | Out-Null

        $Ten = "r0_$Lat"
    } elseif (-not $Ten) {
        throw 'Bước xuat cần -Ten, ví dụ r1_L4_T, r1_L4_K1, r1_L4_K2, r2_L4_T…'
    }

    if (-not (Test-Path $taskFile)) { throw "Chưa có $taskFile. Chạy -Buoc tao trước, hoặc ghi task ID vào tệp đó." }
    $taskId = (Get-Content $taskFile -TotalCount 1).Trim()
    if ($Ten -notmatch "^(r0_$Lat|r[12]_${Lat}_(T|K1|K2))$") { throw "Tên snapshot $Ten không khớp phần việc $Lat." }
    $dest = Join-Path $snapDir "$Ten.csv"
    if (Test-Path $dest) { throw "$dest đã có. Không ghi đè snapshot của lượt khác; xóa tay nếu thật sự muốn xuất lại." }
    Write-Host "== Xuất snapshot $Ten từ task $taskId"
    Invoke-Py @('scripts/export_snapshot.py', '--host', $CvatHost, '--user', $User, '--task', $taskId, '--out', $dest) | Out-Null
    $rows = (Import-Csv $dest | Measure-Object).Count
    Write-Host "Xong: $dest ($rows hộp). Chạy cổng kiểm nhanh:"
    Invoke-Py @('ket-qua/checks.py', $dest, '--data-vf', $DataVF, '--out', (Join-Path $repo "local\flags_$Ten.csv")) | Out-Null
} finally {
    Remove-Item Env:\CVAT_PASSWORD -ErrorAction SilentlyContinue
}
