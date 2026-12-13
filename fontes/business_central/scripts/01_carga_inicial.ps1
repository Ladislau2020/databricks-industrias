<#
.SYNOPSIS
  Carga inicial de dados mestre no Business Central pela API v2.0 (idempotente).

.DESCRIPTION
  Cria categorias, unidade de medida, artigos (do mesmo catalogo usado pelos geradores
  Python), fornecedores e clientes, e regista faturas de compra para dar stock inicial.
  Pode ser corrido varias vezes: o que ja existe nao e duplicado.

.EXAMPLE
  $env:BC_CHAVE = '<password ou chave de acesso a servicos web>'
  .\01_carga_inicial.ps1 -Perfil manufatura -NumClientes 40
#>
param(
    [Parameter(Mandatory)] [ValidateSet('manufatura', 'retalho')] [string] $Perfil,
    [int] $NumClientes = 0,
    [switch] $SemStockInicial
)
Import-Module (Join-Path $PSScriptRoot 'BcApi.psm1') -Force
$null = Initialize-Bc -Perfil $Perfil
$catalogo = Get-Dados "catalogo_$Perfil.json"
$nomes = Get-Dados 'nomes_pt.json'
if ($NumClientes -le 0) { $NumClientes = [int]$catalogo.num_clientes }

# ---------------------------------------------------------------- unidade de medida e categorias
if (-not (Get-BcPorFiltro 'unitsOfMeasure' "code eq 'UN'")) {
    $null = Invoke-Bc -Metodo POST -Caminho 'unitsOfMeasure' -Corpo @{ code = 'UN'; displayName = 'Unidade' }
    Write-Registo 'Unidade de medida UN criada'
}
foreach ($cat in $catalogo.categorias) {
    if (-not (Get-BcPorFiltro 'itemCategories' "code eq '$($cat.codigo)'")) {
        $null = Invoke-Bc -Metodo POST -Caminho 'itemCategories' -Corpo @{ code = $cat.codigo; displayName = $cat.descricao }
        Write-Registo "Categoria $($cat.codigo) criada"
    }
}

# ---------------------------------------------------------------- artigos
# Copia os grupos de registo de um artigo existente da empresa (vindo da CRONUS)
$referencia = @(Get-BcTodos 'items?$top=50' | Where-Object { $_.type -eq 'Inventory' }) | Select-Object -First 1
$camposRegisto = @('generalProductPostingGroupCode', 'inventoryPostingGroupCode', 'taxGroupCode')

foreach ($a in $catalogo.artigos) {
    if (Get-BcPorFiltro 'items' "number eq '$($a.numero)'") { continue }
    $corpo = @{
        number = $a.numero; displayName = $a.descricao; type = 'Inventory'; itemCategoryCode = $a.categoria
        unitPrice = [double]$a.preco_venda; unitCost = [double]$a.custo; baseUnitOfMeasureCode = 'UN'
    }
    if ($referencia) {
        foreach ($c in $camposRegisto) {
            if (($referencia.PSObject.Properties.Name -contains $c) -and $referencia.$c) { $corpo[$c] = $referencia.$c }
        }
    }
    try {
        $null = Invoke-Bc -Metodo POST -Caminho 'items' -Corpo $corpo
        Write-Registo "Artigo $($a.numero) criado"
    }
    catch { Write-Registo "ERRO artigo $($a.numero): $(Get-ErroBc $_)" }
}

# ---------------------------------------------------------------- fornecedores
foreach ($nome in $catalogo.fornecedores) {
    $escapado = $nome.Replace("'", "''")
    if (Get-BcPorFiltro 'vendors' "displayName eq '$escapado'") { continue }
    $loc = $nomes.localidades | Get-Random
    $null = Invoke-Bc -Metodo POST -Caminho 'vendors' -Corpo @{
        displayName = $nome; city = $loc.localidade; country = 'PT'; postalCode = "$($loc.codigo_postal)-001"
    }
    Write-Registo "Fornecedor '$nome' criado"
}

# ---------------------------------------------------------------- clientes (nomes deterministas por indice)
for ($i = 1; $i -le $NumClientes; $i++) {
    $rnd = New-Object System.Random (7000 + $i)
    $apelido = $nomes.apelidos[$rnd.Next($nomes.apelidos.Count)]
    if ($Perfil -eq 'manufatura') {
        $nome = '{0} {1} {2}' -f $nomes.empresas_prefixos[$rnd.Next($nomes.empresas_prefixos.Count)], $apelido,
            $nomes.empresas_sufixos[$rnd.Next($nomes.empresas_sufixos.Count)]
        $tipo = 'Company'
    }
    else {
        $nome = '{0} {1}' -f $nomes.primeiros_nomes[$rnd.Next($nomes.primeiros_nomes.Count)], $apelido
        $tipo = 'Person'
    }
    $nome = "$nome ($i)"
    if (Get-BcPorFiltro 'customers' "displayName eq '$($nome.Replace("'", "''"))'") { continue }
    $loc = $nomes.localidades[$rnd.Next($nomes.localidades.Count)]
    try {
        $null = Invoke-Bc -Metodo POST -Caminho 'customers' -Corpo @{
            displayName = $nome; type = $tipo; city = $loc.localidade; country = 'PT'
            postalCode = '{0}-{1:000}' -f $loc.codigo_postal, $rnd.Next(1, 999)
            email = 'cliente{0}@exemplo.pt' -f $i; phoneNumber = '+351 91{0:0000000}' -f $rnd.Next(1, 9999999)
        }
        Write-Registo "Cliente '$nome' criado"
    }
    catch { Write-Registo "ERRO cliente '$nome': $(Get-ErroBc $_)" }
}

# ---------------------------------------------------------------- stock inicial (faturas de compra registadas)
if (-not $SemStockInicial) {
    $fornecedores = @(foreach ($n in $catalogo.fornecedores) { Get-BcPorFiltro 'vendors' "displayName eq '$($n.Replace("'", "''"))'" })
    $artigosBc = @(foreach ($a in $catalogo.artigos) { Get-BcPorFiltro 'items' "number eq '$($a.numero)'" })
    $grupos = [Math]::Ceiling($artigosBc.Count / [Math]::Max(1, $fornecedores.Count))
    for ($f = 0; $f -lt $fornecedores.Count; $f++) {
        $lote = @($artigosBc | Select-Object -Skip ($f * $grupos) -First $grupos)
        if (-not $lote) { continue }
        try {
            $fatura = Invoke-Bc -Metodo POST -Caminho 'purchaseInvoices' -Corpo @{
                vendorId = $fornecedores[$f].id; invoiceDate = (Get-Date -Format 'yyyy-MM-dd')
                vendorInvoiceNumber = 'INI-{0:yyMMddHHmmss}-{1}' -f (Get-Date), $f
            }
            foreach ($item in $lote) {
                $null = Invoke-Bc -Metodo POST -Caminho "purchaseInvoices($($fatura.id))/purchaseInvoiceLines" -Corpo @{
                    lineType = 'Item'; itemId = $item.id; quantity = (Get-Random -Minimum 100 -Maximum 400)
                    directUnitCost = [double]$item.unitCost
                }
            }
            $null = Invoke-Bc -Metodo POST -Caminho "purchaseInvoices($($fatura.id))/Microsoft.NAV.post"
            Write-Registo "Fatura de compra de stock inicial registada ($($lote.Count) artigos)"
        }
        catch { Write-Registo "ERRO stock inicial (fornecedor $f): $(Get-ErroBc $_)" }
    }
}
Write-Registo "Carga inicial concluida para o perfil $Perfil"
