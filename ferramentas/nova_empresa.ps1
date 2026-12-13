<#
.SYNOPSIS
  Cria o projeto de uma empresa a partir de modelos/empresa.

.EXAMPLE
  .\ferramentas\nova_empresa.ps1 -Empresa hospital_sao_rafael -Industria saude -Nome "Hospital Sao Rafael"
#>
param(
    [Parameter(Mandatory)] [ValidatePattern('^[a-z][a-z0-9_]+$')] [string] $Empresa,
    [Parameter(Mandatory)] [ValidatePattern('^[a-z][a-z0-9_]+$')] [string] $Industria,
    [Parameter(Mandatory)] [string] $Nome
)
$ErrorActionPreference = 'Stop'
$raiz = Resolve-Path (Join-Path $PSScriptRoot '..')
$origem = Join-Path $raiz 'modelos\empresa'
$destino = Join-Path $raiz "industrias\$Industria\$Empresa"
$utf8 = New-Object System.Text.UTF8Encoding $false

Get-ChildItem $origem -Recurse -File | ForEach-Object {
    $relativo = $_.FullName.Substring($origem.Length + 1)
    $alvo = Join-Path $destino $relativo
    if (Test-Path $alvo) { Write-Host "Mantido (ja existe): $relativo"; return }
    New-Item -ItemType Directory -Force (Split-Path $alvo) | Out-Null
    $texto = [IO.File]::ReadAllText($_.FullName, $utf8)
    $texto = $texto.Replace('__EMPRESA__', $Empresa).Replace('__INDUSTRIA__', $Industria).Replace('__NOME__', $Nome)
    [IO.File]::WriteAllText($alvo, $texto, $utf8)
    Write-Host "Criado: $relativo"
}

$gerador = Join-Path $raiz "bibliotecas\gerador\src\gerador_dados\dominios\$Empresa.py"
if (-not (Test-Path $gerador)) {
    $texto = [IO.File]::ReadAllText((Join-Path $raiz 'bibliotecas\gerador\src\gerador_dados\dominios\modelo.py'), $utf8)
    [IO.File]::WriteAllText($gerador, $texto.Replace('SEMENTE = "modelo"', "SEMENTE = `"$Empresa`""), $utf8)
    Write-Host "Criado gerador: dominios\$Empresa.py"
}
Write-Host "`nPronto. Seguinte: cd industrias\$Industria\$Empresa; databricks bundle deploy -t dev"
