<#
PowerShell helper to initialize git, commit, and push to a remote GitHub repository.
Run this AFTER installing Git for Windows and configuring credentials (or using a PAT).

Usage examples:
  # Basic (you'll be prompted for user.name/email if not set)
  .\scripts\push_to_github.ps1 -RemoteUrl 'https://github.com/andy911-creator/repairhhp.git' -Branch 'main' -CommitMessage 'Initial commit from workspace'

  # Provide user name/email and push
  .\scripts\push_to_github.ps1 -RemoteUrl 'https://github.com/andy911-creator/repairhhp.git' -Branch 'main' -CommitMessage 'Initial commit' -UserName 'Andy' -UserEmail 'andy@example.com'

Notes:
- For HTTPS you can authenticate with a GitHub Personal Access Token (PAT).
- For SSH ensure your SSH key is added to your GitHub account and the SSH agent is running.
- This script will NOT try to install Git for you; install Git first and re-run.
#>
param(
    [Parameter(Mandatory=$true)]
    [string]$RemoteUrl,

    [string]$Branch = 'main',
    [string]$CommitMessage = 'Initial commit from workspace',
    [string]$UserName = '',
    [string]$UserEmail = ''
)

function Fail([string]$msg) {
    Write-Error $msg
    exit 1
}

# Check for git availability
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Fail "Git CLI not found. Install Git for Windows (https://git-scm.com/download/win) and re-run this script."
}

Push-Location -Path (Resolve-Path .).Path
try {
    # Initialize repo if needed
    if (-not (Test-Path .git)) {
        git init -b $Branch
        Write-Output "Initialized empty git repository and set default branch to '$Branch'."
    } else {
        Write-Output "Existing git repository detected."
    }

    # Configure user if provided
    if ($UserName -ne '') { git config user.name "${UserName}" }
    if ($UserEmail -ne '') { git config user.email "${UserEmail}" }

    # Create or update .gitignore if it doesn't exist
    if (-not (Test-Path .gitignore)) {
        @'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/
build/
*.egg-info/

# Django
*.log
local_settings.py
db.sqlite3
db.sqlite3-journal
/media
/staticfiles

# Environment
.env
.env.local

# IDE
.vscode/
.idea/
*.swp
*~

# OS
Thumbs.db
.DS_Store
'@ | Out-File -FilePath .gitignore -Encoding UTF8
        Write-Output "Created .gitignore"
    } else {
        Write-Output ".gitignore already present; leaving unchanged."
    }

    # Stage files
    git add -A

    # Commit (if there are changes to commit)
    $status = git status --porcelain
    if ($status -ne '') {
        git commit -m "$CommitMessage"
        Write-Output "Committed changes: $CommitMessage"
    } else {
        Write-Output "No changes to commit."
    }

    # Add remote (if missing) or set-url if remote exists but different
    $remoteExists = git remote | Select-String -Pattern '^origin$' -Quiet
    if (-not $remoteExists) {
        git remote add origin $RemoteUrl
        Write-Output "Added remote 'origin' -> $RemoteUrl"
    } else {
        $current = git remote get-url origin
        if ($current -ne $RemoteUrl) {
            git remote set-url origin $RemoteUrl
            Write-Output "Updated remote 'origin' URL to $RemoteUrl"
        } else {
            Write-Output "Remote 'origin' already set to $RemoteUrl"
        }
    }

    # Ensure branch exists and is checked out
    $currentBranch = git branch --show-current
    if ($currentBranch -ne $Branch) {
        # Create branch if not present
        $branches = git branch --list $Branch
        if ($branches -eq '') {
            git checkout -b $Branch
        } else {
            git checkout $Branch
        }
        Write-Output "Checked out branch '$Branch'"
    }

    # Push and set upstream
    Write-Output "Pushing to remote origin/$Branch..."
    git push -u origin $Branch
    Write-Output "Push completed."

} catch {
    Fail "An error occurred: $_"
} finally {
    Pop-Location
}
