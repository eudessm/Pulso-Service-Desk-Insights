$ErrorActionPreference = "Stop"

$Owner = "eudessm"
$RepoName = "Pulso-Service-Desk-Insights"
$FullRepo = "$Owner/$RepoName"
$ProjectPath = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "`n=== PULSO | PUBLICACAO SEGURA ===" -ForegroundColor Cyan

# 1. Verificar ferramentas
foreach ($tool in @("gh", "git")) {
    if (-not (Get-Command $tool -ErrorAction SilentlyContinue)) {
        throw "Ferramenta nao encontrada: $tool"
    }
}

# 2. Confirmar autenticacao
$LoggedUser = (gh api user --jq ".login" 2>&1 | Out-String).Trim()

if ($LASTEXITCODE -ne 0 -or $LoggedUser -ne $Owner) {
    throw "Autenticacao incorreta. Esperado: $Owner. Encontrado: $LoggedUser"
}

Write-Host "Conta autenticada: $LoggedUser" -ForegroundColor Green

# 3. Verificar se o repositorio ja existe.
# Usa a listagem de repositorios, evitando interpretar HTTP 404 como excecao.
$RepoListOutput = gh repo list $Owner --limit 1000 --json name 2>&1 | Out-String

if ($LASTEXITCODE -ne 0) {
    throw "Nao foi possivel consultar os repositorios da conta."
}

$RepoList = $RepoListOutput | ConvertFrom-Json

$Existing = @(
    $RepoList | Where-Object {
        $_.name -ieq $RepoName
    }
)

if ($Existing.Count -gt 0) {
    throw "O repositorio $FullRepo ja existe. Publicacao interrompida para evitar sobrescrita."
}

Write-Host "Nome disponivel para um novo repositorio." -ForegroundColor Green

# 4. Impedir reutilizacao de repositorio local
$GitDir = Join-Path $ProjectPath ".git"

if (Test-Path $GitDir) {
    throw "A pasta ja contem .git. Nenhuma alteracao realizada."
}

# 5. Verificar identidade Git
$GitName = git config --global user.name
$GitEmail = git config --global user.email

if ([string]::IsNullOrWhiteSpace($GitName) -or
    [string]::IsNullOrWhiteSpace($GitEmail)) {
    throw "Configure git user.name e git user.email."
}

# 6. Inicializar repositorio local
Push-Location $ProjectPath

try {
    git init -b main

    if ($LASTEXITCODE -ne 0) {
        throw "Falha ao inicializar Git."
    }

    git add .

    if ($LASTEXITCODE -ne 0) {
        throw "Falha ao adicionar arquivos."
    }

    git commit -m "Initial commit: Pulso Service Desk Insights"

    if ($LASTEXITCODE -ne 0) {
        throw "Falha ao criar commit."
    }

    # Capturar arquivos efetivamente versionados
    $TrackedFiles = @(git ls-files)

    if ($LASTEXITCODE -ne 0 -or $TrackedFiles.Count -eq 0) {
        throw "Nenhum arquivo foi preparado para publicacao."
    }

    Write-Host "Arquivos versionados: $($TrackedFiles.Count)" -ForegroundColor Green

    # 7. Criar repositorio publico independente
    gh repo create $FullRepo `
        --public `
        --description "Local-first Python analytics and HTML reporting for service desk CSV exports." `
        --source . `
        --remote origin `
        --push

    if ($LASTEXITCODE -ne 0) {
        throw "Falha na criacao ou envio. Confira o estado remoto antes de repetir."
    }

    # 8. Validar proprietario, visibilidade e branch
    $RemoteJson = gh api "repos/$FullRepo" 2>&1 | Out-String

    if ($LASTEXITCODE -ne 0) {
        throw "Nao foi possivel confirmar o repositorio publicado."
    }

    $Remote = $RemoteJson | ConvertFrom-Json

    if ($Remote.full_name -cne $FullRepo) {
        throw "O proprietario ou nome remoto nao corresponde ao esperado."
    }

    if ($Remote.visibility -ne "public") {
        throw "O repositorio nao esta publico."
    }

    if ($Remote.default_branch -ne "main") {
        throw "Branch principal inesperada: $($Remote.default_branch)"
    }

    # 9. Conferir commit remoto
    $LocalCommit = (git rev-parse HEAD).Trim()
    $RemoteCommit = gh api "repos/$FullRepo/commits/main" --jq ".sha"

    if ($LASTEXITCODE -ne 0 -or $LocalCommit -ne $RemoteCommit) {
        throw "O commit remoto nao corresponde ao commit local."
    }

    # 10. Conferir todos os arquivos versionados
    $TreeJson = gh api "repos/$FullRepo/git/trees/main?recursive=1" 2>&1 | Out-String

    if ($LASTEXITCODE -ne 0) {
        throw "Falha ao consultar a arvore de arquivos remota."
    }

    $Tree = $TreeJson | ConvertFrom-Json
    $RemoteFiles = @(
        $Tree.tree |
        Where-Object { $_.type -eq "blob" } |
        ForEach-Object { $_.path }
    )

    $MissingFiles = @(
        $TrackedFiles | Where-Object {
            $_ -notin $RemoteFiles
        }
    )

    if ($MissingFiles.Count -gt 0) {
        throw "Arquivos ausentes no GitHub: $($MissingFiles -join ', ')"
    }

    Write-Host "`n=== PUBLICACAO VERIFICADA ===" -ForegroundColor Green
    Write-Host "Repositorio: $($Remote.html_url)"
    Write-Host "Proprietario: $($Remote.owner.login)"
    Write-Host "Visibilidade: $($Remote.visibility)"
    Write-Host "Branch: $($Remote.default_branch)"
    Write-Host "Commit: $RemoteCommit"
    Write-Host "Arquivos versionados: $($TrackedFiles.Count)"
    Write-Host "Arquivos remotos: $($RemoteFiles.Count)"

    Write-Host "`n=== GITHUB DESKTOP ===" -ForegroundColor Cyan

    $Desktop = Join-Path $env:LOCALAPPDATA "GitHubDesktop\GitHubDesktop.exe"

    if (Test-Path $Desktop) {
        Start-Process -FilePath $Desktop -ArgumentList @($ProjectPath)
        Write-Host "GitHub Desktop aberto." -ForegroundColor Green
    }
    else {
        Write-Warning "GitHub Desktop nao encontrado."
    }

    git status --short --branch
}
finally {
    Pop-Location
}
