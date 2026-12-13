<#
.SYNOPSIS
  Agenda o 02_incremental.ps1 no Agendador de Tarefas do Windows.

.DESCRIPTION
  A tarefa corre com o utilizador atual, a cada N minutos, enquanto a sessao estiver iniciada.
  A chave do BC tem de estar numa variavel de ambiente de UTILIZADOR (nao so da sessao):
    [Environment]::SetEnvironmentVariable('BC_CHAVE', '<chave>', 'User')

.EXAMPLE
  .\03_agendar.ps1 -Perfil manufatura -IntervaloMinutos 60
  .\03_agendar.ps1 -Perfil retalho -Remover
#>
param(
    [Parameter(Mandatory)] [ValidateSet('manufatura', 'retalho')] [string] $Perfil,
    [int] $IntervaloMinutos = 60,
    [int] $Encomendas = 5,
    [switch] $Remover
)
$nome = "databricks-industrias - BC incremental - $Perfil"

if ($Remover) {
    Unregister-ScheduledTask -TaskName $nome -Confirm:$false
    Write-Host "Tarefa '$nome' removida."
    return
}
if (-not [Environment]::GetEnvironmentVariable('BC_CHAVE', 'User')) {
    Write-Warning 'BC_CHAVE nao esta definida ao nivel do utilizador: a tarefa agendada vai falhar.'
}

$script = Join-Path $PSScriptRoot '02_incremental.ps1'
$acao = New-ScheduledTaskAction -Execute 'powershell.exe' `
    -Argument "-NoProfile -ExecutionPolicy Bypass -File `"$script`" -Perfil $Perfil -Encomendas $Encomendas" `
    -WorkingDirectory $PSScriptRoot
$gatilho = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) `
    -RepetitionInterval (New-TimeSpan -Minutes $IntervaloMinutos)
$definicoes = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew

Register-ScheduledTask -TaskName $nome -Action $acao -Trigger $gatilho -Settings $definicoes -Force | Out-Null
Write-Host "Tarefa '$nome' agendada de $IntervaloMinutos em $IntervaloMinutos minutos. Logs em $PSScriptRoot\logs"
