# Checks an installed dot-whale: the window runs and hears the browser extension. ASCII only: run with -File on 5.1.
param([string]$Picture)
$ErrorActionPreference = 'Stop'
$home_ = Join-Path $env:USERPROFILE 'dot-whale'
if (-not (Test-Path (Join-Path ([Environment]::GetFolderPath('Desktop')) 'dot-whale.lnk'))) { throw 'no shortcut' }
function Send($key, $site, $state, $title) {
    $body = @{ key = $key; site = $site; state = $state; title = $title; talk = '/c/1' } | ConvertTo-Json -Compress
    $request = [Net.HttpWebRequest]::Create('http://127.0.0.1:47613/tab')
    $request.Method = 'POST'; $request.ContentType = 'application/json'; $request.Timeout = 5000
    $request.Headers.Add('Origin', 'chrome-extension://test')
    $bytes = [Text.Encoding]::UTF8.GetBytes($body)
    $stream = $request.GetRequestStream(); $stream.Write($bytes, 0, $bytes.Length); $stream.Close()
    $reply = $request.GetResponse(); $code = [int]$reply.StatusCode; $reply.Close(); $code
}
$heard = $false
foreach ($i in 1..30) {
    try { if ((Send 'chrome-1' 'chatgpt' 'busy' 'Trip plan') -eq 200) { $heard = $true; break } } catch { Start-Sleep 1 }
}
if (-not $heard) { throw 'the window does not answer on 47613' }
Send 'chrome-2' 'claude' 'busy' 'Slides' | Out-Null
Start-Sleep 3
Send 'chrome-2' 'claude' 'idle' 'Slides' | Out-Null
Start-Sleep 3
$app = @(Get-CimInstance Win32_Process -Filter "Name='pythonw.exe'" | Where-Object { $_.CommandLine -like '*dotwhale.pyw*' })
if ($app.Count -ne 1) { throw "expected one window, found $($app.Count)" }
$window = Get-Process -Id $app[0].ProcessId
if ($window.MainWindowTitle -ne 'dot-whale') { throw "window title: '$($window.MainWindowTitle)'" }
if (-not (Test-Path (Join-Path $home_ 'window.json'))) { throw 'window place was not saved' }

function Shoot($name) {
    if (-not $name) { return }
    Add-Type -AssemblyName System.Windows.Forms, System.Drawing
    $area = [Windows.Forms.Screen]::PrimaryScreen.Bounds
    $image = New-Object Drawing.Bitmap $area.Width, $area.Height
    [Drawing.Graphics]::FromImage($image).CopyFromScreen($area.Location, [Drawing.Point]::Empty, $area.Size)
    $image.Save((Join-Path (Get-Location) $name))
}

# The first X asks. Nothing closes until an answer is chosen.
$window.CloseMainWindow() | Out-Null
Start-Sleep 2
Shoot ($Picture -replace '\.png$', '-ask.png')
$window.Refresh()
if ($window.HasExited) { throw 'closed without asking' }

# Close (X) minimizes it, it keeps listening, a second start does not open a second window, news brings it back.
Add-Type -Namespace W -Name U -MemberDefinition '[DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);'
function Whales { @(Get-CimInstance Win32_Process -Filter "Name='pythonw.exe'" | Where-Object { $_.CommandLine -like '*dotwhale.pyw*' }) }
function Until($what, $test) { foreach ($i in 1..40) { if (& $test) { return }; Start-Sleep -Milliseconds 250 }; throw $what }
$link = Join-Path ([Environment]::GetFolderPath('Desktop')) 'dot-whale.lnk'
$file = Join-Path $home_ 'window.json'
Stop-Process -Id $app[0].ProcessId -Force; Until 'did not stop' { @(Whales).Count -eq 0 }
$place = Get-Content $file -Raw | ConvertFrom-Json
$place | Add-Member -Force on_close 'hide'; $place.always_on_top = $true
[IO.File]::WriteAllText($file, ($place | ConvertTo-Json -Compress))
Start-Process $link
Until 'no window' { $script:window = (Whales) | ForEach-Object { Get-Process -Id $_.ProcessId }; $window -and $window.MainWindowTitle -eq 'dot-whale' }
$handle = $window.MainWindowHandle
Until 'not listening' { try { (Send 'chrome-3' 'claude' 'busy' 'Slides') -eq 200 } catch { $false } }
Start-Sleep 3
$window.CloseMainWindow() | Out-Null
Until 'X did not minimize' { [W.U]::IsIconic($handle) }
Start-Process $link
Until 'second start did not restore' { -not [W.U]::IsIconic($handle) }
Start-Sleep 3
if (@(Whales).Count -ne 1) { throw 'two windows' }
$window.CloseMainWindow() | Out-Null
Until 'X did not minimize again' { [W.U]::IsIconic($handle) }
Start-Sleep 1
Send 'chrome-3' 'claude' 'idle' 'Slides' | Out-Null
Until 'news did not restore' { -not [W.U]::IsIconic($handle) }
Send 'chrome-1' 'chatgpt' 'busy' 'Trip plan' | Out-Null
Start-Sleep 3
Shoot $Picture
Write-Host 'OK: installed, running, listening'
