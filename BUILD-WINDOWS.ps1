# Build the PC port of Spirit Tracks from YOUR OWN game, on Windows, in one go.
# No WSL, no installs: every tool is downloaded into a work folder (C:\STBuild by
# default) and used from there. Double-click BUILD-WINDOWS.bat, or run:
#
#   powershell -ExecutionPolicy Bypass -File BUILD-WINDOWS.ps1 [-Rom "path\to\game.nds"] [-Work C:\STBuild]
#
# It finds your ROM (next to this folder, in a roms\ folder, or asks), checks it is Spirit
# Tracks (USA) Rev 0 or Rev 1 as dumped from the cartridge, translates the game's code to C and
# compiles dist\st-native-win\ (st-native.exe for Rev 0, st-native-rev1.exe for Rev 1).
# Nothing made from the game is downloaded or uploaded; the result is for you only.
param(
    [string]$Rom = "",
    [string]$Work = "$env:SystemDrive\STBuild",
    [switch]$Clean
)
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"   # Invoke-WebRequest is much faster without the progress bar
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
$Rev0Sha1 = "1f0921b5e99db9d92d24710f1b004e4f3c997b73"
$Rev1Sha1 = "9953bce6ce32c35d084300c32b555b40aa013047"
$ApfixSha1 = "9c48c25a44c11e16956cd69612bde5564b0ddd91"

# pinned versions (the ones the port is built and tested with)
$DecompCommit = "00c6fc7e5799b0f5cafeca1a2313c13e292f00b4"
$DsdVersion = "v0.12.0"
$PyVersion = "3.12.7"
$GccZip = "https://github.com/brechtsanders/winlibs_mingw/releases/download/16.2.0posix-14.0.0-ucrt-r1/winlibs-x86_64-posix-seh-gcc-16.2.0-mingw-w64ucrt-14.0.0-r1.zip"
$SdlVersion = "2.32.10"
$UnicornVersion = "2.1.4"

function Say($n, $text) { Write-Host ""; Write-Host "== $n  $text" -ForegroundColor Cyan }
function Fail($text) { Write-Host ""; Write-Host $text -ForegroundColor Red; Read-Host "Press Enter to close"; exit 1 }
function Fetch($url, $out) {
    if (Test-Path $out) { return }
    Write-Host "   downloading $(Split-Path -Leaf $out) ..."
    $tmp = "$out.part"
    Invoke-WebRequest -Uri $url -OutFile $tmp -UseBasicParsing
    Move-Item $tmp $out -Force
}
function Unzip($zip, $dest) {
    if (Test-Path $dest) { return }
    Write-Host "   unpacking $(Split-Path -Leaf $zip) ..."
    Expand-Archive -Path $zip -DestinationPath "$dest.part" -Force
    Move-Item "$dest.part" $dest -Force
}
function Sha1($p) { (Get-FileHash -Algorithm SHA1 -LiteralPath $p).Hash.ToLower() }

try {
    if ($Work -match " ") { Fail "The work folder can't have spaces in its path (the compiler's tools don't like them): $Work" }
    if ($Clean -and (Test-Path $Work)) { Remove-Item -Recurse -Force $Work }
    New-Item -ItemType Directory -Force -Path $Work, "$Work\dl" | Out-Null

    Say "1/7" "your ROM"
    if (-not $Rom) {
        $cands = @()
        foreach ($d in @($Here, (Split-Path -Parent $Here), "$Here\roms", "$(Split-Path -Parent $Here)\roms")) {
            if (Test-Path $d) { $cands += Get-ChildItem -LiteralPath $d -Filter *.nds -File -ErrorAction SilentlyContinue }
        }
        foreach ($c in $cands) {
            if ($c.Length -eq 134217728) { $s = Sha1 $c.FullName; if ($s -eq $Rev0Sha1 -or $s -eq $Rev1Sha1) { $Rom = $c.FullName; break } }
        }
    }
    if (-not $Rom) {
        Add-Type -AssemblyName System.Windows.Forms
        $dlg = New-Object System.Windows.Forms.OpenFileDialog
        $dlg.Title = "Your Spirit Tracks (USA) ROM"
        $dlg.Filter = "DS ROM (*.nds)|*.nds"
        if ($dlg.ShowDialog() -ne "OK") { Fail "No ROM chosen." }
        $Rom = $dlg.FileName
    }
    $sum = Sha1 $Rom
    if ($sum -eq $Rev0Sha1) { $Rev = 0 } elseif ($sum -eq $Rev1Sha1) { $Rev = 1 }
    elseif ($sum -eq $ApfixSha1) { Fail "This is a Rev 0 dump with an anti-piracy patch (`"_apfix`"):`n$Rom`nThe released program plays it, but building from source needs the clean dump of your cartridge (Rev 0 or Rev 1)." }
    else { Fail "That isn't a Spirit Tracks (USA) ROM this port is made for:`n$Rom`nDump your own cartridge of the USA release (Rev 0 or Rev 1) and try again." }
    Write-Host "   $Rom (Rev $Rev)"

    Say "2/7" "Python $PyVersion (portable)"
    $Py = "$Work\python\python.exe"
    if (-not (Test-Path $Py)) {
        Fetch "https://www.python.org/ftp/python/$PyVersion/python-$PyVersion-embed-amd64.zip" "$Work\dl\python.zip"
        Unzip "$Work\dl\python.zip" "$Work\python"
        # the embeddable Python ignores site-packages until "import site" is switched on
        $pth = Get-ChildItem "$Work\python\python*._pth" | Select-Object -First 1
        (Get-Content $pth.FullName) -replace '^#\s*import site', 'import site' | Set-Content $pth.FullName
        Fetch "https://bootstrap.pypa.io/get-pip.py" "$Work\dl\get-pip.py"
        & $Py "$Work\dl\get-pip.py" --no-warn-script-location | Out-Null
    }
    & $Py -m pip install --quiet --no-warn-script-location pyyaml "unicorn==$UnicornVersion"
    if ($LASTEXITCODE -ne 0) { Fail "pip couldn't install pyyaml / unicorn." }

    Say "3/7" "GCC (WinLibs, portable)"
    Fetch $GccZip "$Work\dl\gcc.zip"
    Unzip "$Work\dl\gcc.zip" "$Work\gcc"
    $GccBin = (Get-ChildItem -Path "$Work\gcc" -Recurse -Filter gcc.exe | Select-Object -First 1).DirectoryName
    $env:PATH = "$GccBin;$env:PATH"

    Say "4/7" "SDL $SdlVersion and Unicorn $UnicornVersion"
    Fetch "https://github.com/libsdl-org/SDL/releases/download/release-$SdlVersion/SDL2-devel-$SdlVersion-mingw.zip" "$Work\dl\sdl.zip"
    Unzip "$Work\dl\sdl.zip" "$Work\sdl"
    $Sdl = (Get-ChildItem -Path "$Work\sdl" -Recurse -Directory -Filter x86_64-w64-mingw32 | Select-Object -First 1).FullName
    $UcPkg = & $Py -c "import unicorn, os; print(os.path.dirname(unicorn.__file__))"
    $UcDll = (Get-ChildItem -Path $UcPkg -Recurse -Filter unicorn.dll | Select-Object -First 1).FullName
    $UcInc = (Get-ChildItem -Path $UcPkg -Recurse -Directory -Filter include -ErrorAction SilentlyContinue | Where-Object { Test-Path "$($_.FullName)\unicorn\unicorn.h" } | Select-Object -First 1).FullName
    if (-not $UcInc) {   # headers from the Unicorn source release
        Fetch "https://github.com/unicorn-engine/unicorn/archive/refs/tags/$UnicornVersion.zip" "$Work\dl\unicorn-src.zip"
        Unzip "$Work\dl\unicorn-src.zip" "$Work\unicorn-src"
        $UcInc = (Get-ChildItem -Path "$Work\unicorn-src" -Directory | Select-Object -First 1).FullName + "\include"
    }
    if (-not $UcDll -or -not $Sdl) { Fail "Unicorn or SDL didn't unpack as expected." }

    Say "5/7" "where the game's code is (zeldaret/st; Rev 1: this repository's tools\rev1) and your ROM's files"
    Fetch "https://github.com/AetiasHax/ds-decomp/releases/download/$DsdVersion/dsd-windows-x86_64.exe" "$Work\dl\dsd.exe"
    if ($Rev -eq 0) {
        Fetch "https://github.com/zeldaret/st/archive/$DecompCommit.zip" "$Work\dl\decomp.zip"
        Unzip "$Work\dl\decomp.zip" "$Work\decomp-src"
        $Root = (Get-ChildItem -Path "$Work\decomp-src" -Directory | Select-Object -First 1).FullName
        $Ver = "usa"
    } else {
        $Root = "$Work\rev1"; $Ver = "usa1"
        if (Test-Path "$Root\config\usa1") { Remove-Item -Recurse -Force "$Root\config\usa1" }
        New-Item -ItemType Directory -Force -Path "$Root\config" | Out-Null
        Copy-Item -Recurse "$Here\tools\rev1\config-usa1" "$Root\config\usa1"
    }
    if (Test-Path "$Root\extract\$Ver") { Remove-Item -Recurse -Force "$Root\extract\$Ver" }
    & "$Work\dl\dsd.exe" rom extract --rom $Rom --output-path "$Root\extract\$Ver" | Out-Null
    if ($LASTEXITCODE -ne 0) { Fail "Extracting the ROM failed." }

    Say "6/7" "translating the game's code to C"
    $Src = "$Work\src"
    if (Test-Path $Src) { Remove-Item -Recurse -Force $Src }
    New-Item -ItemType Directory -Force -Path $Src | Out-Null
    Copy-Item -Recurse "$Here\runtime", "$Here\recomp" $Src
    if (Test-Path "$Work\gen") { Remove-Item -Recurse -Force "$Work\gen" }
    & $Py "$Src\recomp\recomp.py" $Root --out "$Work\gen"
    if ($LASTEXITCODE -ne 0) { Fail "The translator failed." }

    Say "7/7" "compiling (several minutes; uses every core)"
    $B = "$Work\build"
    if (Test-Path $B) { Remove-Item -Recurse -Force $B }
    New-Item -ItemType Directory -Force -Path $B | Out-Null
    $Exe = if ($Rev -eq 1) { "st-native-rev1.exe" } else { "st-native.exe" }
    $Version = (Get-Content "$Here\VERSION" -Raw).Trim()
    $va, $vb, $vc = ($Version.Split('.') + @('0', '0', '0'))[0..2]
    # the icon (from your ROM's banner) and the version resource
    $IconDef = ""
    & $Py "$Here\tools\make_icon.py" $Rom "$B\ph.ico" | Out-Null
    if ($LASTEXITCODE -eq 0) { $IconDef = "-DPH_ICON" }
    # (a small .rc with the values, so no quoting passes through the command line)
    $rc = "#define GAME_ST 1`r`n#define PH_VA $va`r`n#define PH_VB $vb`r`n#define PH_VC $vc`r`n#define PH_VSTR `"$Version`"`r`n"
    if ($IconDef) { $rc += "#define PH_ICON 1`r`n" }
    $rc += "#include `"ph.rc`"`r`n"
    Set-Content -Path "$B\version.rc" -Value $rc -Encoding ASCII
    & windres -I "$B" -I "$Src\runtime\include" -I "$Src\runtime\win" "$B\version.rc" -O coff -o "$B\ph_res.o"
    if ($LASTEXITCODE -ne 0) { Fail "The version resource failed." }
    $W = $Work -replace '\\', '/'
    $SdlF = $Sdl -replace '\\', '/'; $UcIncF = $UcInc -replace '\\', '/'; $UcDllF = $UcDll -replace '\\', '/'
    $mk = @"
CC := gcc
GEN := $W/gen
RT := $W/src/runtime/src
GOBJS := `$(patsubst `$(GEN)/%.c,gen_%.o,`$(wildcard `$(GEN)/*.c))
ROBJS := `$(patsubst `$(RT)/%.c,rt_%.o,`$(wildcard `$(RT)/*.c))
INC := -I$W/src/runtime/include -I$UcIncF -I$SdlF/include
GFLAGS := -std=gnu17 -fpermissive -O1 -fno-stack-protector -w -fno-strict-aliasing `$(INC)
RFLAGS := -std=gnu17 -fpermissive -O2 -fno-stack-protector -fno-reorder-functions -fno-reorder-blocks-and-partition -w -fno-strict-aliasing -DPH_SDL -DGAME_ST -DPH_VERSION=\"$Version\" -DPH_DLG_FILE=\"$W/src/runtime/data/dialogue.txt\" `$(INC)
include $W/src/runtime/link_order.mk
${Exe}: `$(LINKOBJS) ph_res.o
	`$(CC) -mwindows -o `$@ `$^ $UcDllF -L$SdlF/lib -lSDL2 -lcomdlg32 -lwinhttp -Wl,-Bstatic -lwinpthread -Wl,-Bdynamic -static-libgcc -Wl,--stack,16777216 -Wl,--disable-dynamicbase,--disable-high-entropy-va -s
gen_%.o: `$(GEN)/%.c
	`$(CC) `$(GFLAGS) -c `$< -o `$@
rt_%.o: `$(RT)/%.c `$(wildcard $W/src/runtime/include/*.h) `$(wildcard `$(RT)/*.inc)
	`$(CC) `$(RFLAGS) -c `$< -o `$@
rt_dialogue.o: $W/src/runtime/data/dialogue.txt
"@
    Set-Content -Path "$B\Makefile" -Value $mk -Encoding ASCII
    $jobs = [Environment]::ProcessorCount
    Push-Location $B
    & mingw32-make -j $jobs SHELL=cmd.exe
    $ok = $LASTEXITCODE -eq 0
    Pop-Location
    if (-not $ok) { Fail "Compiling failed (see the messages above)." }

    $Out = "$Here\dist\st-native-win"
    New-Item -ItemType Directory -Force -Path $Out | Out-Null
    Copy-Item "$B\$Exe", $UcDll, "$Sdl\bin\SDL2.dll" $Out -Force
    Copy-Item "$Here\docs\CONTROLS.txt" $Out -Force -ErrorAction SilentlyContinue
    Remove-Item -Recurse -Force "$Root\extract" -ErrorAction SilentlyContinue   # the files from your ROM
    Write-Host ""
    Write-Host "Done: $Out" -ForegroundColor Green
    Write-Host "Put your bios7.bin / bios9.bin next to it (or it asks on first start), then double-click $Exe."
    Write-Host "This build contains code translated from your copy of the game: it's for you only. Don't share it."
    Read-Host "Press Enter to close"
} catch {
    Fail "Something went wrong: $($_.Exception.Message)"
}
