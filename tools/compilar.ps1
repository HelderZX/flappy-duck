# Compila o projeto GameMaker para Windows pela linha de comandos, com a licença de quem está
# com sessão iniciada no GameMaker deste computador. O jogo fica em build\windows\FlappyDuck.exe.
#   powershell -File tools\compilar.ps1
$raiz = Split-Path $PSScriptRoot -Parent
$runtime = Get-ChildItem 'C:\ProgramData\GameMakerStudio2\Cache\runtimes' -Directory | Sort-Object { [version]($_.Name -replace 'runtime-', '') } | Select-Object -Last 1
$utilizador = Get-ChildItem "$env:APPDATA\GameMakerStudio2" -Directory | Where-Object { Test-Path "$($_.FullName)\licence.plist" } | Select-Object -First 1
$saida = "$raiz\build\windows"
Remove-Item $saida -Recurse -Force -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force $saida, "$raiz\build\cache", "$raiz\build\temp" | Out-Null
& "$($runtime.FullName)\bin\igor\windows\x64\Igor.exe" --project="$raiz\FlappyDuck.yyp" --user="$($utilizador.FullName)" `
    --runtimePath="$($runtime.FullName)" --cache="$raiz\build\cache" --temp="$raiz\build\temp" `
    --of="$saida\FlappyDuck.zip" -r=VM -- windows PackageZip > "$raiz\build\compilar.log"
# O último passo (fazer o zip) falha sempre nesta versão; o que conta é o executável
if (Test-Path "$saida\FlappyDuck.exe") { "Feito: $saida\FlappyDuck.exe" }
else { Select-String -Path "$raiz\build\compilar.log" -Pattern 'rror' | Select-Object -First 30 | ForEach-Object { $_.Line }; exit 1 }
