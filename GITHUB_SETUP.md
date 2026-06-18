# 🚀 GitHub Setup Instructions

Step-by-step guide to publish this project on GitHub.

## Step 1: Check Git Installation

Check if git is installed:

```bash
git --version
```

If git is not installed:
- **macOS**: `brew install git` or download from https://git-scm.com
- **Linux**: `sudo apt-get install git` or `sudo yum install git`
- **Windows**: download from https://git-scm.com

## Step 2: Configure Git (if not already configured)

```bash
# Set your name
git config --global user.name "Your Name"

# Set your email (same as on GitHub)
git config --global user.email "your.email@example.com"

# Verify settings
git config --list
```

## Step 3: Create Repository on GitHub

1. Open https://github.com
2. Sign in to your account
3. Click "+" in top right corner → "New repository"
4. Fill in:
   - **Repository name**: `webseal-log-analyzer` (or other name)
   - **Description**: `Production-grade parser and visualizer for IBM WebSEAL pdweb.debug logs`
   - **Public** or **Private** (your choice)
   - ❌ DO NOT check "Add README" or "Add .gitignore" (we already have them)
5. Click "Create repository"

## Step 4: Initialize Local Repository

Execute commands in project directory:

```bash
# Initialize git repository
git init

# Add all files
git add .

# First commit
git commit -m "Initial commit: WebSEAL Log Parser & Viewer"

# Rename branch to main (if needed)
git branch -M main
```

## Step 5: Connect to GitHub

Replace `YOUR_USERNAME` and `REPO_NAME` with your values:

```bash
# Add remote repository
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git

# Verify
git remote -v
```

## Step 6: Push Code to GitHub

```bash
# First push
git push -u origin main
```

On first push, GitHub may request authentication:

### Option A: Personal Access Token (recommended)

1. Open https://github.com/settings/tokens
2. "Generate new token" → "Generate new token (classic)"
3. Select expiration and access rights (minimum `repo`)
4. Copy token (it won't be shown again!)
5. When prompted for password, paste token instead of password

### Option B: SSH Key

```bash
# Generate SSH key
ssh-keygen -t ed25519 -C "your.email@example.com"

# Copy public key
cat ~/.ssh/id_ed25519.pub

# Add key on GitHub:
# Settings → SSH and GPG keys → New SSH key
```

Then change remote URL:

```bash
git remote set-url origin git@github.com:YOUR_USERNAME/REPO_NAME.git
git push -u origin main
```

## Step 7: Verification

Open your repository on GitHub and verify all files are uploaded:

- ✅ README.md
- ✅ USAGE_EXAMPLES.md
- ✅ LICENSE
- ✅ .gitignore
- ✅ webseal_parser.py
- ✅ webseal_viewer.html
- ❌ files/pdweb.debug.log (should be excluded)

## Further Work

### Adding Changes

```bash
# Check status
git status

# Add modified files
git add filename.py
# or all files
git add .

# Create commit
git commit -m "Description of changes"

# Push to GitHub
git push
```

### Creating Branches

```bash
# Create new branch
git checkout -b feature-name

# Switch to main
git checkout main

# Merge branch
git merge feature-name
```

### Useful Commands

```bash
# Commit history
git log --oneline

# Undo changes in file
git checkout -- filename

# View changes
git diff

# Clone repository
git clone https://github.com/YOUR_USERNAME/REPO_NAME.git
```

## Setup GitHub Pages (optional)

If you want to host the visualizer online:

1. In repository settings → Pages
2. Source: Deploy from a branch
3. Branch: main, folder: / (root)
4. Save

Visualizer will be available at:
`https://YOUR_USERNAME.github.io/REPO_NAME/webseal_viewer.html`

## Add Badges to README

You can add to the beginning of README.md:

```markdown
![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.7+-blue.svg)
![Status](https://img.shields.io/badge/status-production-green.svg)
```

## Troubleshooting

### Error: "remote origin already exists"

```bash
git remote remove origin
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git
```

### Error: "failed to push some refs"

```bash
# First pull changes from GitHub
git pull origin main --rebase
git push
```

### Authentication error

- Make sure you're using correct token or SSH key
- Check token access rights
- Try SSH instead of HTTPS or vice versa

---

**Done!** Your project is now on GitHub 🎉