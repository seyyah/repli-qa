$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
Add-Type -AssemblyName System.Speech
$voice = New-Object System.Speech.Synthesis.SpeechSynthesizer
$voice.SelectVoice('Microsoft Tolga')
$clips = Get-Content catalog.json -Encoding UTF8 -Raw | ConvertFrom-Json
foreach ($clip in $clips) {
    $wav = Join-Path $PSScriptRoot ('media/' + $clip.id + '.wav')
    $voice.SetOutputToWaveFile($wav)
    $voice.Speak($clip.transcript)
    $voice.SetOutputToNull()
    ffmpeg -y -v error -i $wav -ac 1 -b:a 56k ('media/' + $clip.id + '.mp3')
    if ($LASTEXITCODE -ne 0) { throw 'FFmpeg ses dönüşümü başarısız.' }
    Remove-Item -LiteralPath $wav
}
$voice.Dispose()
ffmpeg -y -v error -f lavfi -i 'aevalsrc=0.05*sin(2*PI*220*t)*sin(PI*t/2)^2+0.02*sin(2*PI*330*t)*sin(PI*t/2)^2:d=2:s=24000' -b:a 48k media/bekleme.mp3
if ($LASTEXITCODE -ne 0) { throw 'Bekleme sesi üretilemedi.' }
