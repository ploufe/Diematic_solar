#!/bin/bash

# Script to automatically bump version and publish to GitHub
# Usage: ./publish-version.sh "commit message"

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Get commit message from argument or ask user
if [ -z "$1" ]; then
    echo -e "${YELLOW}📝 Enter commit message:${NC}"
    read COMMIT_MSG
else
    COMMIT_MSG="$1"
fi

# Get current version from config.yaml
CURRENT_VERSION=$(grep 'version:' diematic_solar/config.yaml | head -1 | sed 's/.*version: "\(.*\)"/\1/')

echo -e "${YELLOW}📦 Current version: ${GREEN}$CURRENT_VERSION${NC}"

# Parse version parts (X.Y.Z)
IFS='.' read -ra VERSION_PARTS <<< "$CURRENT_VERSION"
MAJOR="${VERSION_PARTS[0]}"
MINOR="${VERSION_PARTS[1]}"
PATCH="${VERSION_PARTS[2]}"

# Increment patch version
NEW_PATCH=$((PATCH + 1))
NEW_VERSION="$MAJOR.$MINOR.$NEW_PATCH"

echo -e "${YELLOW}🚀 New version: ${GREEN}$NEW_VERSION${NC}"

# Step 1: Commit changes
echo -e "${YELLOW}1️⃣  Committing changes...${NC}"
git add -A
git commit -m "$COMMIT_MSG

Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>"

# Step 2: Push to main
echo -e "${YELLOW}2️⃣  Pushing to GitHub...${NC}"
git push origin main

# Step 3: Update version in config.yaml
echo -e "${YELLOW}3️⃣  Updating config.yaml version...${NC}"
sed -i "s/version: \"$CURRENT_VERSION\"/version: \"$NEW_VERSION\"/" diematic_solar/config.yaml

# Step 4: Update version in addons.json
echo -e "${YELLOW}4️⃣  Updating addons.json version...${NC}"
sed -i "s/\"version\": \"$CURRENT_VERSION\"/\"version\": \"$NEW_VERSION\"/" addons.json

# Step 5: Commit version bump
echo -e "${YELLOW}5️⃣  Committing version bump to $NEW_VERSION...${NC}"
git add diematic_solar/config.yaml addons.json
git commit -m "Bump version to $NEW_VERSION

Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>"

# Step 6: Push version bump
echo -e "${YELLOW}6️⃣  Pushing version bump...${NC}"
git push origin main

# Step 7: Create and push tag
echo -e "${YELLOW}7️⃣  Creating tag v$NEW_VERSION...${NC}"
git tag "v$NEW_VERSION"
git push origin "v$NEW_VERSION"

echo -e "${GREEN}✅ Done! Version $NEW_VERSION published to GitHub${NC}"
echo -e "${GREEN}📱 Home Assistant will detect the update automatically${NC}"
