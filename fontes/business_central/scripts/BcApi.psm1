# Funcoes de acesso a API v2.0 do Business Central (PowerShell 5.1+)
# Ficheiro so com caracteres ASCII de proposito: o PowerShell 5.1 le .ps1 sem BOM como ANSI.

Set-StrictMode -Version 2
$ErrorActionPreference = 'Stop'

$script:Headers = $null
$script:Api = $null
$script:EmpresaUrl = $null
$script:RaizRepo = (Resolve-Path (Join-Path $PSScriptRoot '..\..\..')).Path

function Initialize-Bc {
    <# Le config.json, prepara a autenticacao e localiza a empresa do perfil. #>
    param(
        [Parameter(Mandatory)] [ValidateSet('manufatura', 'retalho')] [string] $Perfil,
        [string] $CaminhoConfig = (Join-Path $PSScriptRoot 'config.json'),
        [switch] $SemEmpresa
    )
    if (-not (Test-Path $CaminhoConfig)) {
        throw "Falta $CaminhoConfig. Copie config.exemplo.json para config.json e ajuste."
    }
    $cfg = Get-Content $CaminhoConfig -Raw -Encoding UTF8 | ConvertFrom-Json
    $chave = $env:BC_CHAVE
    if (-not $chave -and ($cfg.PSObject.Properties.Name -contains 'chave')) { $chave = $cfg.chave }
    if (-not $chave) { throw 'Defina a variavel de ambiente BC_CHAVE (password ou chave de acesso a servicos web).' }

    $token = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes("$($cfg.utilizador):$chave"))
    $script:Headers = @{ Authorization = "Basic $token"; Accept = 'application/json' }
    $script:Api = "$($cfg.urlBase.TrimEnd('/'))/api/v2.0"

    $nome = $cfg.empresas.$Perfil
    if (-not $SemEmpresa) {
        $filtro = [Uri]::EscapeDataString("name eq '$($nome.Replace("'", "''"))'")
        $res = Invoke-Bc -Caminho "$script:Api/companies?`$filter=$filtro" -Absoluto
        if (-not $res.value) { throw "Empresa '$nome' nao existe no BC. Corra 00_criar_empresas.ps1 primeiro." }
        $script:EmpresaUrl = "$script:Api/companies($($res.value[0].id))"
        Write-Host "BC: empresa '$nome' ($($res.value[0].id))"
    }
    return $cfg
}

function Invoke-Bc {
    param(
        [string] $Metodo = 'GET',
        [Parameter(Mandatory)] [string] $Caminho,
        $Corpo = $null,
        [switch] $Absoluto,
        [string] $ETag
    )
    $url = if ($Absoluto) { $Caminho } else { "$script:EmpresaUrl/$Caminho" }
    $h = $script:Headers.Clone()
    if ($ETag) { $h['If-Match'] = $ETag }
    $p = @{ Method = $Metodo; Uri = $url; Headers = $h }
    if ($null -ne $Corpo) {
        $json = $Corpo | ConvertTo-Json -Depth 10 -Compress
        $p.Body = [Text.Encoding]::UTF8.GetBytes($json)
        $p.ContentType = 'application/json; charset=utf-8'
    }
    Invoke-RestMethod @p
}

function Get-BcTodos {
    <# GET com paginacao (@odata.nextLink). #>
    param([Parameter(Mandatory)] [string] $Caminho)
    $resultado = @()
    $url = "$script:EmpresaUrl/$Caminho"
    while ($url) {
        $pagina = Invoke-Bc -Caminho $url -Absoluto
        $resultado += @($pagina.value)
        $url = $null
        if ($pagina.PSObject.Properties.Name -contains '@odata.nextLink') { $url = $pagina.'@odata.nextLink' }
    }
    return $resultado
}

function Get-BcPorFiltro {
    param([Parameter(Mandatory)] [string] $Entidade, [Parameter(Mandatory)] [string] $Filtro)
    $f = [Uri]::EscapeDataString($Filtro)
    return @((Invoke-Bc -Caminho "$Entidade`?`$filter=$f").value)
}

function Get-Dados {
    <# Le um ficheiro JSON partilhado com o gerador Python (fonte unica dos catalogos). #>
    param([Parameter(Mandatory)] [string] $Nome)
    $caminho = Join-Path $script:RaizRepo "bibliotecas\gerador\src\gerador_dados\dados\$Nome"
    return Get-Content $caminho -Raw -Encoding UTF8 | ConvertFrom-Json
}

function Write-Registo {
    param([string] $Mensagem)
    $pasta = Join-Path $PSScriptRoot 'logs'
    if (-not (Test-Path $pasta)) { New-Item -ItemType Directory $pasta | Out-Null }
    $linha = '{0:yyyy-MM-dd HH:mm:ss}  {1}' -f (Get-Date), $Mensagem
    Add-Content -Path (Join-Path $pasta ('bc_{0:yyyyMMdd}.log' -f (Get-Date))) -Value $linha -Encoding UTF8
    Write-Host $linha
}

function Get-ErroBc {
    param($Erro)
    $msg = $Erro.Exception.Message
    if ($Erro.ErrorDetails -and $Erro.ErrorDetails.Message) { $msg = $Erro.ErrorDetails.Message }
    return $msg
}

Export-ModuleMember -Function Initialize-Bc, Invoke-Bc, Get-BcTodos, Get-BcPorFiltro, Get-Dados, Write-Registo, Get-ErroBc
