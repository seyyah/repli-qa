# Windows'un Türkçe sesiyle (tr-TR) SSML -> WAV. Ağ bağlantısı gerektirmez.
# Kullanım: powershell -File tts_tr.ps1 -JsonPath isler.json -OutDir cikti\
# isler.json: [{ "id": "ERT01_00", "ssml": "<speak ...>...</speak>" }, ...]
param([Parameter(Mandatory)][string]$JsonPath, [Parameter(Mandatory)][string]$OutDir)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Media.SpeechSynthesis.SpeechSynthesizer, Windows.Media.SpeechSynthesis, ContentType = WindowsRuntime]
$null = [Windows.Storage.Streams.DataReader, Windows.Storage.Streams, ContentType = WindowsRuntime]
$asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and
    $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Wait-Op($op, [Type]$t) { $task = $asTask.MakeGenericMethod($t).Invoke($null, @($op)); $null = $task.Wait(-1); $task.Result }

$synth = New-Object Windows.Media.SpeechSynthesis.SpeechSynthesizer
$voice = [Windows.Media.SpeechSynthesis.SpeechSynthesizer]::AllVoices | Where-Object { $_.Language -eq 'tr-TR' } | Select-Object -First 1
if (-not $voice) { throw "Türkçe (tr-TR) ses yüklü değil: Ayarlar > Zaman ve dil > Konuşma" }
$synth.Voice = $voice
foreach ($it in (Get-Content -Raw -Encoding UTF8 $JsonPath | ConvertFrom-Json)) {
    $stream = Wait-Op ($synth.SynthesizeSsmlToStreamAsync($it.ssml)) ([Windows.Media.SpeechSynthesis.SpeechSynthesisStream])
    $reader = New-Object Windows.Storage.Streams.DataReader($stream.GetInputStreamAt(0))
    $n = [uint32]$stream.Size
    $null = Wait-Op ($reader.LoadAsync($n)) ([uint32])
    $bytes = New-Object byte[] $n
    $reader.ReadBytes($bytes)
    [IO.File]::WriteAllBytes((Join-Path $OutDir ($it.id + '.wav')), $bytes)
}
