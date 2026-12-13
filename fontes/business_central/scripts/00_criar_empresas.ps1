<#
.SYNOPSIS
  Cria as empresas demo no Business Central copiando a empresa modelo (CRONUS).

.DESCRIPTION
  Copiar a CRONUS garante que a nova empresa ja tem grupos de registo, series de numeracao,
  armazens e configuracao contabilistica - sem isso nao e possivel registar faturas.
  Usa o modulo BcContainerHelper (Copy-CompanyInBcContainer) se existir; caso contrario
  mostra os passos para o fazer na interface do BC.

.EXAMPLE
  .\00_criar_empresas.ps1 -Perfil manufatura
#>
param(
    [Parameter(Mandatory)] [ValidateSet('manufatura', 'retalho')] [string] $Perfil
)
Import-Module (Join-Path $PSScriptRoot 'BcApi.psm1') -Force
$cfg = Initialize-Bc -Perfil $Perfil -SemEmpresa
$destino = $cfg.empresas.$Perfil

$existentes = (Invoke-Bc -Caminho "$($cfg.urlBase.TrimEnd('/'))/api/v2.0/companies" -Absoluto).value.name
if ($existentes -contains $destino) {
    Write-Host "A empresa '$destino' ja existe. Nada a fazer."
    return
}

if (Get-Module -ListAvailable -Name BcContainerHelper) {
    Import-Module BcContainerHelper
    Write-Host "A copiar '$($cfg.empresaModelo)' para '$destino' no container '$($cfg.nomeContainer)'..."
    Copy-CompanyInBcContainer -containerName $cfg.nomeContainer `
        -sourceCompanyName $cfg.empresaModelo -destinationCompanyName $destino
    Write-Host 'Empresa criada. Siga com: .\01_carga_inicial.ps1 -Perfil' $Perfil
}
else {
    Write-Host @"
O modulo BcContainerHelper nao esta instalado. Crie a empresa na interface do BC:
  1. Abra http://$($cfg.nomeContainer)/BC e pesquise 'Empresas'.
  2. Selecione '$($cfg.empresaModelo)' e escolha 'Copiar'.
  3. Nome da nova empresa: $destino
Depois corra: .\01_carga_inicial.ps1 -Perfil $Perfil
"@
}
