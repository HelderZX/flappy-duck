# Compila o projeto GameMaker pela linha de comandos, com a conta que abriu o GameMaker pela última vez
# neste computador.
#   powershell -File tools\compilar.ps1              jogo de Windows, em build\windows
#   powershell -File tools\compilar.ps1 browser      jogo de browser, em build\html5 (tools\pagina.py põe-no em web)
#   powershell -File tools\compilar.ps1 android      pacote da loja (AAB) e APK em build\android (caminhos e chave: Preferências do GameMaker)
param([string]$Destino = 'windows')
$raiz = Split-Path $PSScriptRoot -Parent
$runtime = Get-ChildItem 'C:\ProgramData\GameMakerStudio2\Cache\runtimes' -Directory | Sort-Object { [version]($_.Name -replace 'runtime-', '') } | Select-Object -Last 1
$utilizador = Get-ChildItem "$env:APPDATA\GameMakerStudio2" -Directory | Where-Object { Test-Path "$($_.FullName)\timestamp" } | Sort-Object { (Get-Item "$($_.FullName)\timestamp").LastWriteTime } | Select-Object -Last 1
$pasta = @{ browser = 'html5'; android = 'android' }[$Destino]; if (-not $pasta) { $pasta = 'windows' }
$saida = "$raiz\build\$pasta"
$registo = "$raiz\build\compilar-$pasta.log"
$inicio = Get-Date
if ($Destino -eq 'browser') { Remove-Item $saida -Recurse -Force -ErrorAction SilentlyContinue }
New-Item -ItemType Directory -Force $saida, "$raiz\build\cache-$pasta", "$raiz\build\temp-$pasta" | Out-Null
# Sem isto o Gradle deixa um processo aberto que prende o registo e o script nunca acaba
$env:GRADLE_OPTS = '-Dorg.gradle.daemon=false'
$igor = "$($runtime.FullName)\bin\igor\windows\x64\Igor.exe"
$comuns = "--project=$raiz\FlappyDuck.yyp", "--user=$($utilizador.FullName)", "--runtimePath=$($runtime.FullName)", "--cache=$raiz\build\cache-$pasta", "--temp=$raiz\build\temp-$pasta"
if ($Destino -eq 'browser') { & $igor @comuns "--of=$saida\jogo" -r=VM -- HTML5 folder > $registo }
elseif ($Destino -eq 'android') { & $igor @comuns "--of=$saida\FlappyDuck.aab" "--tf=$saida\FlappyDuck.aab" -r=VM -- Android Package > $registo
  Copy-Item "$raiz\build\cache-android\Android\Default\*\build\outputs\apk\release\*.apk" "$saida\FlappyDuck.apk" -Force -ErrorAction SilentlyContinue }
else { & $igor @comuns "--of=$saida\FlappyDuck.zip" -r=VM -- windows PackageZip > $registo }
# O Igor queixa-se sempre no fim (em Windows falha o zip); o que conta é o ficheiro do jogo ter saído
$alvo = @{ browser = "$saida\index.html"; android = "$saida\*.aab" }[$Destino]; if (-not $alvo) { $alvo = "$saida\*.exe" }
$feito = Get-ChildItem $alvo -ErrorAction SilentlyContinue | Where-Object { $_.LastWriteTime -ge $inicio } | Select-Object -First 1
if ($feito) { "Feito: $($feito.FullName)" }
else { Select-String -Path $registo -Pattern 'rror|Reason Code' | Select-Object -First 30 | ForEach-Object { $_.Line }; exit 1 }
# "Permission Error" quer dizer que o GameMaker não tem sessão iniciada: abre-o, entra na conta e repete.
