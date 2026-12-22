# Compila o projeto GameMaker para Windows pela linha de comandos, com a conta que abriu o GameMaker
# pela última vez neste computador. O jogo fica em build\windows\FlappyDuck.exe.
#   powershell -File tools\compilar.ps1
$raiz = Split-Path $PSScriptRoot -Parent
$runtime = Get-ChildItem 'C:\ProgramData\GameMakerStudio2\Cache\runtimes' -Directory | Sort-Object { [version]($_.Name -replace 'runtime-', '') } | Select-Object -Last 1
$utilizador = Get-ChildItem "$env:APPDATA\GameMakerStudio2" -Directory | Where-Object { Test-Path "$($_.FullName)\timestamp" } | Sort-Object { (Get-Item "$($_.FullName)\timestamp").LastWriteTime } | Select-Object -Last 1
$saida = "$raiz\build\windows"
$inicio = Get-Date
New-Item -ItemType Directory -Force $saida, "$raiz\build\cache", "$raiz\build\temp" | Out-Null
& "$($runtime.FullName)\bin\igor\windows\x64\Igor.exe" --project="$raiz\FlappyDuck.yyp" --user="$($utilizador.FullName)" `
    --runtimePath="$($runtime.FullName)" --cache="$raiz\build\cache" --temp="$raiz\build\temp" `
    --of="$saida\FlappyDuck.zip" -r=VM -- windows PackageZip > "$raiz\build\compilar.log"
# O último passo (fazer o zip) falha sempre nesta versão; o que conta é o executável
if ((Test-Path "$saida\FlappyDuck.exe") -and (Get-Item "$saida\FlappyDuck.exe").LastWriteTime -ge $inicio) { "Feito: $saida\FlappyDuck.exe" }
else { Select-String -Path "$raiz\build\compilar.log" -Pattern 'rror|Reason Code' | Select-Object -First 30 | ForEach-Object { $_.Line }; exit 1 }
# "Permission Error" quer dizer que o GameMaker não tem sessão iniciada: abre-o, entra na conta e repete.
