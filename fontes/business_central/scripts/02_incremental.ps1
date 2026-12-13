<#
.SYNOPSIS
  Gera atividade nova no Business Central: encomendas de venda, envios/faturas,
  compras, alteracoes de limite de credito e de precos.

.DESCRIPTION
  Pensado para ser agendado (03_agendar.ps1). Cada execucao cria um pequeno lote de
  documentos; a ingestao no Databricks apanha-os pelo lastModifiedDateTime.

.EXAMPLE
  .\02_incremental.ps1 -Perfil retalho -Encomendas 8 -Compras 1
#>
param(
    [Parameter(Mandatory)] [ValidateSet('manufatura', 'retalho')] [string] $Perfil,
    [int] $Encomendas = 5,
    [int] $Compras = 1,
    [double] $ProbabilidadeFaturar = 0.7
)
Import-Module (Join-Path $PSScriptRoot 'BcApi.psm1') -Force
$null = Initialize-Bc -Perfil $Perfil
$catalogo = Get-Dados "catalogo_$Perfil.json"
$prefixo = $catalogo.prefixo_artigo

$clientes = @(Get-BcTodos 'customers' | Where-Object { $_.blocked -eq ' ' -or -not $_.blocked })
$artigos = @(Get-BcTodos ("items?`$filter=" + [Uri]::EscapeDataString("startswith(number,'$prefixo-')")))
$vendaveis = @($artigos | Where-Object { $n = $_.number; ($catalogo.artigos | Where-Object { $_.numero -eq $n }).popularidade -gt 0 })
$fornecedores = @(foreach ($n in $catalogo.fornecedores) { Get-BcPorFiltro 'vendors' "displayName eq '$($n.Replace("'", "''"))'" })
if (-not $clientes -or -not $vendaveis) { throw 'Sem clientes ou artigos: corra 01_carga_inicial.ps1 primeiro.' }

$hoje = Get-Date -Format 'yyyy-MM-dd'
$criadas = 0; $faturadas = 0

# ---------------------------------------------------------------- vendas
for ($i = 0; $i -lt $Encomendas; $i++) {
    $cliente = $clientes | Get-Random
    try {
        $enc = Invoke-Bc -Metodo POST -Caminho 'salesOrders' -Corpo @{ customerId = $cliente.id; orderDate = $hoje }
        foreach ($item in ($vendaveis | Get-Random -Count (Get-Random -Minimum 1 -Maximum 5))) {
            $qtd = if ($Perfil -eq 'manufatura') { Get-Random -Minimum 5 -Maximum 60 } else { Get-Random -Minimum 1 -Maximum 6 }
            $null = Invoke-Bc -Metodo POST -Caminho "salesOrders($($enc.id))/salesOrderLines" -Corpo @{
                lineType = 'Item'; itemId = $item.id; quantity = $qtd
            }
        }
        $criadas++
        if ((Get-Random -Maximum 1.0) -lt $ProbabilidadeFaturar) {
            $null = Invoke-Bc -Metodo POST -Caminho "salesOrders($($enc.id))/Microsoft.NAV.shipAndInvoice"
            $faturadas++
        }
    }
    catch { Write-Registo "ERRO encomenda para '$($cliente.displayName)': $(Get-ErroBc $_)" }
}

# ---------------------------------------------------------------- compras (reposicao de stock)
for ($i = 0; $i -lt $Compras -and $fornecedores; $i++) {
    try {
        $fatura = Invoke-Bc -Metodo POST -Caminho 'purchaseInvoices' -Corpo @{
            vendorId = ($fornecedores | Get-Random).id; invoiceDate = $hoje
            vendorInvoiceNumber = 'REP-{0:yyMMddHHmmss}-{1}' -f (Get-Date), $i
        }
        foreach ($item in ($artigos | Get-Random -Count (Get-Random -Minimum 2 -Maximum 6))) {
            $null = Invoke-Bc -Metodo POST -Caminho "purchaseInvoices($($fatura.id))/purchaseInvoiceLines" -Corpo @{
                lineType = 'Item'; itemId = $item.id; quantity = (Get-Random -Minimum 20 -Maximum 150)
                directUnitCost = [double]$item.unitCost
            }
        }
        $null = Invoke-Bc -Metodo POST -Caminho "purchaseInvoices($($fatura.id))/Microsoft.NAV.post"
    }
    catch { Write-Registo "ERRO compra: $(Get-ErroBc $_)" }
}

# ---------------------------------------------------------------- alteracoes de dados mestre (CDC / SCD)
if ((Get-Random -Maximum 1.0) -lt 0.3) {
    $c = $clientes | Get-Random
    try {
        $null = Invoke-Bc -Metodo PATCH -Caminho "customers($($c.id))" -ETag $c.'@odata.etag' -Corpo @{
            creditLimit = [double](5000, 10000, 25000, 50000 | Get-Random)
        }
        Write-Registo "Limite de credito alterado: $($c.displayName)"
    }
    catch { Write-Registo "ERRO limite de credito: $(Get-ErroBc $_)" }
}
if ((Get-Random -Maximum 1.0) -lt 0.15) {
    $a = $artigos | Get-Random
    $novo = [Math]::Round([double]$a.unitPrice * (Get-Random -Minimum 0.97 -Maximum 1.08), 2)
    try {
        $null = Invoke-Bc -Metodo PATCH -Caminho "items($($a.id))" -ETag $a.'@odata.etag' -Corpo @{ unitPrice = $novo }
        Write-Registo "Preco de $($a.number): $($a.unitPrice) -> $novo"
    }
    catch { Write-Registo "ERRO preco: $(Get-ErroBc $_)" }
}

Write-Registo "Incremental $Perfil : $criadas encomendas criadas, $faturadas enviadas e faturadas, $Compras compras"
