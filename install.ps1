# dot-whale 설치와 업데이트. 관리자 권한은 필요 없다. PowerShell에서 한 줄로 부른다:
#   irm https://raw.githubusercontent.com/andyr3135-oss/dot-whale/main/install.ps1 | iex
# ZIP으로 받았으면 install.cmd를 두 번 누른다. (Windows PowerShell이 한글을 잘못 읽으므로 -File로 부르지 않는다)
#
# 하는 일: Python 확인(없으면 python.org에서 받아 내 계정에만 설치) -> 파일 복사 -> 라이브러리 -> 바로가기 -> 실행
# 이미 있는 config.json(노드 설정)과 window.json(창 자리)은 그대로 둔다.

function Install-DotWhale {
    $ErrorActionPreference = 'Stop'
    $ProgressPreference = 'SilentlyContinue'      # 켜 두면 내려받기가 몇 배 느려진다
    [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
    $target = if ($env:DOTWHALE_HOME) { $env:DOTWHALE_HOME } else { Join-Path $env:USERPROFILE 'dot-whale' }
    $temp = Join-Path ([IO.Path]::GetTempPath()) ('dot-whale-' + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory $temp | Out-Null
    try {
        Write-Host '1/5 Python을 찾는 중'
        $python = Find-WhalePython
        if (-not $python) { $python = Install-WhalePython $temp }
        Write-Host "    $python"

        Write-Host "2/5 파일을 넣는 중: $target"
        $source = $env:DOTWHALE_SOURCE            # install.cmd가 자기 폴더를 적어 준다
        if (-not $source) {
            $zip = Join-Path $temp 'dot-whale.zip'
            Invoke-WebRequest -UseBasicParsing 'https://github.com/andyr3135-oss/dot-whale/archive/refs/heads/main.zip' -OutFile $zip
            Expand-Archive $zip $temp
            $source = Join-Path $temp 'dot-whale-main'
        }
        $source = (Resolve-Path $source).Path.TrimEnd('\')
        if (-not (Test-Path (Join-Path $source 'dotwhale.pyw'))) { throw "dot-whale 파일을 찾지 못했어요: $source" }
        New-Item -ItemType Directory -Force $target | Out-Null
        $target = (Resolve-Path $target).Path.TrimEnd('\')
        Stop-Whale $target
        if ($source -ne $target) {
            Get-ChildItem $source -Force | Where-Object { $_.Name -notin '.git', '.github', 'libs', 'config.json', 'window.json' } |
                Copy-Item -Destination $target -Recurse -Force
        }

        Write-Host '3/5 SSH 라이브러리를 준비하는 중'
        $libs = Join-Path $target 'libs'
        $mark = Join-Path $libs 'installed.txt'   # 무엇으로 깔았는지. 같으면 다시 깔지 않는다
        $want = "$python`n" + [IO.File]::ReadAllText((Join-Path $target 'requirements.txt'))
        if (-not (Test-Path $mark) -or [IO.File]::ReadAllText($mark) -ne $want) {
            if (Test-Path $libs) { Remove-Item $libs -Recurse -Force }
            & $python -m pip install --quiet --disable-pip-version-check --target $libs -r (Join-Path $target 'requirements.txt')
            if ($LASTEXITCODE) { throw '라이브러리를 받지 못했어요. 인터넷 연결을 확인하고 다시 해 보세요.' }
            [IO.File]::WriteAllText($mark, $want)
        }
        & icacls $libs /reset /T /C /Q | Out-Null  # 관리자 창에서 깔면 일반 권한으로 못 읽게 되는 일을 막는다

        Write-Host '4/5 설정과 바로가기를 만드는 중'
        $config = Join-Path $target 'config.json'
        if (-not (Test-Path $config)) {
            $show = if (Get-Command claude -ErrorAction SilentlyContinue) { 'true' } else { 'false' }  # 없으면 회색 고래만 뜬다
            [IO.File]::WriteAllText($config, "{`n  `"always_on_top`": true,`n  `"local`": { `"name`": `"내 PC`", `"show`": $show },`n  `"vms`": []`n}`n")
        }
        & $python (Join-Path $target 'shortcut.py')
        if ($LASTEXITCODE) { throw '바로가기를 만들지 못했어요.' }

        $me = New-Object Security.Principal.WindowsPrincipal ([Security.Principal.WindowsIdentity]::GetCurrent())
        if ($me.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator) -and -not $env:DOTWHALE_START) {
            Write-Host '5/5 관리자 창이라 바로 켜지 않았어요. 바탕 화면의 dot-whale을 두 번 누르세요.'
        } else {
            Write-Host '5/5 고래를 부르는 중'
            Start-Process (Join-Path ([Environment]::GetFolderPath('Desktop')) 'dot-whale.lnk')
        }
        $extension = Join-Path $target 'extension'
        Write-Host ''
        Write-Host '설치했어요. 다음부터는 바탕 화면의 dot-whale을 두 번 누르세요.' -ForegroundColor Green
        Write-Host 'ChatGPT와 Claude 웹 고래는 브라우저에 한 번 넣어야 해요 (브라우저가 자동 설치를 막아요):'
        Write-Host '  1. 주소창에 chrome://extensions (Edge는 edge://extensions)'
        Write-Host '  2. 개발자 모드 켜기 -> 압축해제된 확장 프로그램을 로드'
        Write-Host "  3. 이 폴더 고르기: $extension"
        Write-Host '  4. 열려 있던 ChatGPT와 Claude 탭 새로 고침 (업데이트했을 때는 확장 프로그램의 새로 고침 단추도)'
    } finally {
        Remove-Item $temp -Recurse -Force -ErrorAction SilentlyContinue
    }
}

function Find-WhalePython {
    # 쓸 수 있는 Python(3.10 이상, 64비트, 창 기능 포함)의 경로. Microsoft Store로 보내는 가짜 python은 여기서 걸러진다.
    if ($env:DOTWHALE_NEW_PYTHON) { return }      # 시험용: 없는 것처럼 군다
    $ErrorActionPreference = 'Continue'
    $check = 'import sys,tkinter,pip;ok=sys.version_info>=(3,10)and(sys.maxsize>2**32);print(sys.executable if ok else str())'
    $tries = @(, @('py', '-3')) + @(, @('python')) + @(, @((Get-WhalePythonPath)))
    foreach ($try in $tries) {
        if (-not (Get-Command $try[0] -ErrorAction SilentlyContinue)) { continue }
        $rest = @($try | Select-Object -Skip 1) + @('-c', $check)
        try { $found = & $try[0] @rest 2>$null | Select-Object -Last 1 } catch { continue }
        if ($LASTEXITCODE -eq 0 -and $found -and (Test-Path $found)) { return $found }
    }
}

function Get-WhalePythonPath { Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312\python.exe' }

function Install-WhalePython($temp) {
    Write-Host '    없어서 python.org의 Python 3.12를 내 계정에 설치해요 (1~3분)'
    $setup = Join-Path $temp 'python-setup.exe'
    Invoke-WebRequest -UseBasicParsing 'https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe' -OutFile $setup
    $sign = Get-AuthenticodeSignature $setup
    if ($sign.Status -ne 'Valid' -or $sign.SignerCertificate.Subject -notmatch 'Python Software Foundation') {
        throw '받은 Python 설치 파일의 서명이 맞지 않아 멈췄어요.'
    }
    $done = Start-Process $setup '/quiet InstallAllUsers=0 PrependPath=0 Include_launcher=0 Include_test=0 Include_doc=0' -Wait -PassThru
    $python = Get-WhalePythonPath
    if ($done.ExitCode -or -not (Test-Path $python)) {
        throw "Python을 설치하지 못했어요 (코드 $($done.ExitCode)). https://www.python.org/downloads/ 에서 직접 설치한 뒤 다시 해 보세요."
    }
    $python
}

function Stop-Whale($folder) {
    # 이 폴더에서 켠 고래 창만 끈다. 켜져 있으면 라이브러리를 바꿀 수 없다.
    $app = Join-Path $folder 'dotwhale.pyw'
    Get-CimInstance Win32_Process -Filter "Name='pythonw.exe'" |
        Where-Object { $_.CommandLine -and $_.CommandLine.IndexOf($app, [StringComparison]::OrdinalIgnoreCase) -ge 0 } |
        ForEach-Object { Stop-Process -Id $_.ProcessId -Force; Wait-Process -Id $_.ProcessId -Timeout 10 -ErrorAction SilentlyContinue }
}

Install-DotWhale
