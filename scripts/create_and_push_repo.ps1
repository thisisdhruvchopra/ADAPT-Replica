<#
create_and_push_repo.ps1

Interactive helper to initialize a local git repository, commit the current workspace,
and push to a GitHub remote. Designed to be run locally by the repository owner.

Security notes:
- This script does NOT store or transmit credentials. If using HTTPS remotes you will
  be prompted by Git for credentials or use a credential helper. Prefer `gh auth login`
  or SSH keys for automated workflows.
- Do NOT include real credentials or secrets in the repo. Review sensitive files before pushing.

Usage:
  Open PowerShell in the repo root (C:\Users\dhruvc\Desktop\APT38) and run:
    .\scripts\create_and_push_repo.ps1

#>

Set-StrictMode -Version Latest

function Abort($msg){ Write-Host $msg -ForegroundColor Red; exit 1 }

if (-not (Get-Command git -ErrorAction SilentlyContinue)){
  Abort "Git is not installed or not on PATH. Install Git and re-run this script."
}

$cwd = (Get-Location).ProviderPath
Write-Host "Repository root: $cwd"

if (Test-Path "$cwd\.git"){
  Write-Host ".git already exists. This script will not reinitialize an existing repo." -ForegroundColor Yellow
  $choice = Read-Host "Do you want to (1) add/commit and push to existing repo, (2) abort? Enter 1 or 2"
  if ($choice -ne '1') { Abort "Aborted by user." }
}

# Offer to use GitHub CLI if available
if (Get-Command gh -ErrorAction SilentlyContinue){
  Write-Host "GitHub CLI (gh) detected. You can create and push the repo using gh." -ForegroundColor Cyan
  $useGh = Read-Host "Create GitHub repo using 'gh' and push current directory? (y/N)"
  if ($useGh -match '^[Yy]'){
    try{
      gh repo create --public --source=. --remote=origin --push --confirm
      Write-Host "Repo created and pushed using gh." -ForegroundColor Green
      exit 0
    } catch {
      Write-Host "gh failed: $_" -ForegroundColor Red
      Write-Host "Falling back to manual remote setup." -ForegroundColor Yellow
    }
  }
}

Write-Host "This script will initialize a git repo (if needed), commit files, and push to a remote." -ForegroundColor Green
Write-Host "Please ensure you have reviewed the repository for secrets before pushing." -ForegroundColor Yellow

$confirm = Read-Host "Proceed? (y/N)"
if ($confirm -notmatch '^[Yy]') { Abort "Aborted by user." }

try{
  if (-not (Test-Path "$cwd\.git")){
    git init
    Write-Host "Initialized new git repository." -ForegroundColor Green
  }
  git add --all
  git commit -m "Initial import: ADAPT research scaffold" -q
} catch {
  # If there's nothing to commit, continue
  Write-Host "Warning during commit: $_" -ForegroundColor Yellow
}

# Ensure branch name
try{ git branch -M main } catch {}

$remote = Read-Host "Enter Git remote URL (e.g. https://github.com/you/repo.git) OR leave blank to get instructions to create a remote"
if ([string]::IsNullOrWhiteSpace($remote)){
  Write-Host "No remote provided. To create a GitHub repo and get a remote URL you can:" -ForegroundColor Cyan
  Write-Host "  - use the GitHub web UI (https://github.com/new), then paste the repo URL here" -ForegroundColor Cyan
  Write-Host "  - or install GitHub CLI and run 'gh repo create'" -ForegroundColor Cyan
  $remote = Read-Host "Paste the Git remote URL now"
}

if ([string]::IsNullOrWhiteSpace($remote)) { Abort "No remote URL supplied. Aborting." }

try{
  # If remote exists, set-url; otherwise add
  $existing = git remote
  if ($existing -match 'origin'){
    git remote set-url origin $remote
  } else {
    git remote add origin $remote
  }
  git push -u origin main
  Write-Host "Push complete. Repository is now on origin." -ForegroundColor Green
} catch {
  Write-Host "Push failed: $_" -ForegroundColor Red
  Write-Host "If the remote requires authentication, ensure your credentials (PAT or SSH key) are set up and try again." -ForegroundColor Yellow
  exit 1
}
