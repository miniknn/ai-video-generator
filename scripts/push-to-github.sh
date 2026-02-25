#!/bin/bash

# AI Video Generator - GitHub Push Script
# This script helps publish the skill to GitHub

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "🎬 AI Video Generator - GitHub Push Script"
echo "============================================"
echo ""

# Check if gh CLI is installed
if ! command -v gh &> /dev/null; then
    echo "❌ Error: GitHub CLI (gh) is not installed"
    echo "Please install it first:"
    echo "  npm install -g @cli/cli"
    exit 1
fi

# Check if gh is authenticated
echo "🔍 Checking GitHub authentication..."
if ! gh auth status &> /dev/null; then
    echo "❌ Error: Not logged in to GitHub"
    echo "Please login first:"
    echo "  gh auth login"
    exit 1
fi
echo "✅ GitHub CLI is authenticated"
echo ""

# Get GitHub username
GITHUB_USER=$(gh api user --jq '.login')
echo "👤 GitHub username: $GITHUB_USER"
echo ""

# Repository name
REPO_NAME="ai-video-generator"
REPO_URL="https://github.com/$GITHUB_USER/$REPO_NAME.git"

echo "📁 Repository: $REPO_URL"
echo ""

# Check if repository exists
if gh repo view $REPO_NAME &> /dev/null; then
    echo "✅ Repository already exists: $REPO_NAME"
    echo "  Remote URL: $REPO_URL"
    echo ""
else
    echo "📦 Creating new repository..."
    gh repo create $REPO_NAME --public --source=. --remote=origin --description="AI Video Generator - Create videos from scripts with intelligent chapter parsing, model management, and system diagnostics" --confirm
    echo "✅ Repository created: $REPO_NAME"
    echo ""
fi

# Configure git
echo "🔧 Configuring git..."
git remote add origin $REPO_URL 2>/dev/null || git remote set-url origin $REPO_URL
git config user.name "OpenClaw AI Bot"
git config user.email "openclaw-ai@github.com"

# Update branch
echo "🔄 Setting main branch..."
git branch -M main

# Push to GitHub
echo "🚀 Pushing to GitHub..."
git push -u origin main

echo ""
echo "✅ Success! Your skill is now on GitHub:"
echo "   $REPO_URL"
echo ""
echo "📚 Files included:"
echo "   ✅ ai_video_generator.py"
echo "   ✅ SKILL.md"
echo "   ✅ README.md"
echo "   ✅ requirements.txt"
echo "   ✅ .env.example"
echo "   ✅ LICENSE"
echo "   ✅ .gitignore"
echo "   ✅ .github/workflows/push.yml"
echo ""
echo "🎯 Next steps:"
echo "   1. Visit your repository to view files"
echo "   2. Enable GitHub Actions for automation"
echo "   3. Share your skill with the community!"
echo ""
echo "🎉 Done!"
