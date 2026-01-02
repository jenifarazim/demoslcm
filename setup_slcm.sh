#!/bin/bash

###############################################################################
# SLCM Setup Script
# This script automates the setup of bench, app, and site for SLCM
###############################################################################

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
BENCH_DIR="${BENCH_DIR:-$HOME/bench}"
APP_NAME="slcm"
SITE_NAME="${SITE_NAME:-slcm.localhost}"
MARIADB_ROOT_PASSWORD="${MARIADB_ROOT_PASSWORD:-admin}"
ADMIN_PASSWORD="${ADMIN_PASSWORD:-admin}"

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  SLCM Setup Script${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Function to check if command exists
command_exists() {
	command -v "$1" >/dev/null 2>&1
}

# Check prerequisites
echo -e "${YELLOW}Checking prerequisites...${NC}"

if ! command_exists python3; then
	echo -e "${RED}Error: Python 3 is not installed${NC}"
	exit 1
fi

if ! command_exists git; then
	echo -e "${RED}Error: Git is not installed${NC}"
	exit 1
fi

if ! command_exists node; then
	echo -e "${RED}Error: Node.js is not installed${NC}"
	exit 1
fi

echo -e "${GREEN}✓ Prerequisites check passed${NC}"
echo ""

# Step 1: Install bench
echo -e "${YELLOW}Step 1: Installing/Updating bench...${NC}"
if command_exists bench; then
	echo -e "${GREEN}✓ Bench is already installed${NC}"
	bench --version
else
	echo "Installing bench..."
	pip3 install frappe-bench
	echo -e "${GREEN}✓ Bench installed successfully${NC}"
fi
echo ""

# Step 2: Initialize bench directory
echo -e "${YELLOW}Step 2: Setting up bench directory...${NC}"
if [ -d "$BENCH_DIR" ]; then
	echo -e "${YELLOW}Bench directory already exists at $BENCH_DIR${NC}"
	read -p "Do you want to use existing bench? (y/n): " -n 1 -r
	echo
	if [[ ! $REPLY =~ ^[Yy]$ ]]; then
		echo "Exiting. Please remove $BENCH_DIR or set a different BENCH_DIR"
		exit 1
	fi
else
	echo "Initializing bench directory at $BENCH_DIR..."
	bench init --frappe-branch version-15 --python python3 "$BENCH_DIR"
	echo -e "${GREEN}✓ Bench initialized${NC}"
fi
echo ""

# Step 3: Navigate to bench directory
cd "$BENCH_DIR"

# Step 4: Get SLCM app
echo -e "${YELLOW}Step 3: Installing SLCM app...${NC}"
if [ -d "apps/$APP_NAME" ]; then
	echo -e "${YELLOW}App already exists. Updating...${NC}"
	cd "apps/$APP_NAME"
	git pull || echo "Not a git repository, skipping pull"
	cd ../..
else
	# Check if we're running from SLCM directory
	if [ -f "setup.py" ] || [ -f "pyproject.toml" ]; then
		echo "Copying current directory as app..."
		cp -r . "apps/$APP_NAME"
		cd "apps/$APP_NAME"
		rm -rf .git 2>/dev/null || true
		cd ../..
	else
		echo "Please run this script from the SLCM app directory"
		echo "Or provide the app path:"
		read -p "Enter SLCM app path (or press Enter to skip): " APP_PATH
		if [ -n "$APP_PATH" ] && [ -d "$APP_PATH" ]; then
			cp -r "$APP_PATH" "apps/$APP_NAME"
		else
			echo "Getting app from current directory..."
			APP_DIR=$(dirname "$(readlink -f "$0")")
			if [ -f "$APP_DIR/setup.py" ] || [ -f "$APP_DIR/pyproject.toml" ]; then
				cp -r "$APP_DIR" "apps/$APP_NAME"
			else
				echo -e "${RED}Error: Could not find SLCM app${NC}"
				exit 1
			fi
		fi
	fi
fi
echo -e "${GREEN}✓ App installed${NC}"
echo ""

# Step 5: Install app
echo -e "${YELLOW}Step 4: Installing app in bench...${NC}"
bench get-app "$APP_NAME" "apps/$APP_NAME" || bench get-app "$APP_NAME" .
echo -e "${GREEN}✓ App added to bench${NC}"
echo ""

# Step 6: Create site
echo -e "${YELLOW}Step 5: Creating site...${NC}"
if bench --site "$SITE_NAME" list-apps >/dev/null 2>&1; then
	echo -e "${YELLOW}Site $SITE_NAME already exists${NC}"
	read -p "Do you want to recreate it? (y/n): " -n 1 -r
	echo
	if [[ $REPLY =~ ^[Yy]$ ]]; then
		bench drop-site "$SITE_NAME" --force --no-backup
		bench new-site "$SITE_NAME" \
			--mariadb-root-password "$MARIADB_ROOT_PASSWORD" \
			--admin-password "$ADMIN_PASSWORD" \
			--no-mariadb-socket
		echo -e "${GREEN}✓ Site recreated${NC}"
	else
		echo -e "${GREEN}✓ Using existing site${NC}"
	fi
else
	bench new-site "$SITE_NAME" \
		--mariadb-root-password "$MARIADB_ROOT_PASSWORD" \
		--admin-password "$ADMIN_PASSWORD" \
		--no-mariadb-socket
	echo -e "${GREEN}✓ Site created${NC}"
fi
echo ""

# Step 7: Install app in site
echo -e "${YELLOW}Step 6: Installing app in site...${NC}"
bench --site "$SITE_NAME" install-app "$APP_NAME"
echo -e "${GREEN}✓ App installed in site${NC}"
echo ""

# Step 8: Set up permissions
echo -e "${YELLOW}Step 7: Setting up permissions...${NC}"
bench --site "$SITE_NAME" console <<EOF
from slcm.slcm.utils.permissions import setup_permissions
setup_permissions()
print("Permissions setup completed!")
EOF
echo -e "${GREEN}✓ Permissions configured${NC}"
echo ""

# Step 9: Build assets
echo -e "${YELLOW}Step 8: Building assets...${NC}"
bench build --app "$APP_NAME"
echo -e "${GREEN}✓ Assets built${NC}"
echo ""

# Summary
echo -e "${BLUE}========================================${NC}"
echo -e "${GREEN}Setup completed successfully!${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""
echo -e "Bench Directory: ${GREEN}$BENCH_DIR${NC}"
echo -e "Site Name: ${GREEN}$SITE_NAME${NC}"
echo -e "Admin Password: ${GREEN}$ADMIN_PASSWORD${NC}"
echo ""
echo -e "${YELLOW}Next steps:${NC}"
echo "1. Start the development server:"
echo "   ${BLUE}cd $BENCH_DIR${NC}"
echo "   ${BLUE}bench start${NC}"
echo ""
echo "2. Access the site:"
echo "   ${BLUE}http://$SITE_NAME:8000${NC}"
echo ""
echo "3. Login with:"
echo "   Username: ${GREEN}Administrator${NC}"
echo "   Password: ${GREEN}$ADMIN_PASSWORD${NC}"
echo ""
echo "4. Configure initial data:"
echo "   - Create Academic Years"
echo "   - Create Academic Terms"
echo "   - Create Departments"
echo "   - Create Programs"
echo "   - Create Course Master and Courses"
echo ""
echo -e "${BLUE}For more details, see SETUP_GUIDE.md${NC}"

