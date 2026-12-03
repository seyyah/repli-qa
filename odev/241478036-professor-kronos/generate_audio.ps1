$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Media.SpeechSynthesis.SpeechSynthesizer, Windows.Media.SpeechSynthesis, ContentType = WindowsRuntime]
$null = [Windows.Media.SpeechSynthesis.SpeechSynthesisStream, Windows.Media.SpeechSynthesis, ContentType = WindowsRuntime]
$asTask = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.IsGenericMethodDefinition -and
    $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
} | Select-Object -First 1
$synth = New-Object Windows.Media.SpeechSynthesis.SpeechSynthesizer
try {
    $voice = [Windows.Media.SpeechSynthesis.SpeechSynthesizer]::AllVoices |
        Where-Object Language -eq 'tr-TR' | Select-Object -First 1
    if (!$voice) { throw 'A Windows tr-TR speech voice is required.' }
    $synth.Voice = $voice
    $clips = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'catalog.json') -Raw -Encoding UTF8 | ConvertFrom-Json
    foreach ($clip in $clips) {
        $operation = $synth.SynthesizeTextToStreamAsync($clip.transcript)
        $task = $asTask.MakeGenericMethod([Windows.Media.SpeechSynthesis.SpeechSynthesisStream]).Invoke($null, @($operation))
        $stream = $task.GetAwaiter().GetResult()
        $inputStream = [System.IO.WindowsRuntimeStreamExtensions]::AsStreamForRead($stream)
        $file = [System.IO.File]::Create((Join-Path $PSScriptRoot "static/media/$($clip.audio)"))
        try { $inputStream.CopyTo($file) } finally { $file.Dispose(); $inputStream.Dispose() }
        Write-Output "$($clip.audio) - $($voice.DisplayName)"
    }
} finally { $synth.Dispose() }
