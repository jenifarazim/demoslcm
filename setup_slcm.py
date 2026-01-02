#!/usr/bin/env python3
"""
Python setup script for SLCM (Student Life Cycle Management) Frappe App.

This script automates the setup of bench, app, and site for SLCM.
Can be used as an alternative to the bash script.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path


class Colors:
	"""ANSI color codes for terminal output."""
	RED = '\033[0;31m'
	GREEN = '\033[0;32m'
	YELLOW = '\033[1;33m'
	BLUE = '\033[0;34m'
	NC = '\033[0m'  # No Color


def print_colored(message, color=Colors.NC):
	"""Print colored message."""
	print(f"{color}{message}{Colors.NC}")


def run_command(cmd, check=True, capture_output=False):
	"""Run shell command and return result."""
	try:
		if capture_output:
			result = subprocess.run(
				cmd, shell=True, check=check,
				capture_output=True, text=True
			)
			return result.stdout.strip()
		else:
			subprocess.run(cmd, shell=True, check=check)
			return True
	except subprocess.CalledProcessError as e:
		if check:
			print_colored(f"Error: {e}", Colors.RED)
			sys.exit(1)
		return False


def command_exists(cmd):
	"""Check if command exists."""
	return shutil.which(cmd) is not None


def check_prerequisites():
	"""Check if all prerequisites are installed."""
	print_colored("Checking prerequisites...", Colors.YELLOW)
	
	required = {
		'python3': 'Python 3',
		'git': 'Git',
		'node': 'Node.js',
	}
	
	missing = []
	for cmd, name in required.items():
		if not command_exists(cmd):
			missing.append(name)
		else:
			print_colored(f"✓ {name} found", Colors.GREEN)
	
	if missing:
		print_colored(f"Error: Missing prerequisites: {', '.join(missing)}", Colors.RED)
		sys.exit(1)
	
	print()


def install_bench():
	"""Install or update bench."""
	print_colored("Step 1: Installing/Updating bench...", Colors.YELLOW)
	
	if command_exists('bench'):
		print_colored("✓ Bench is already installed", Colors.GREEN)
		run_command("bench --version")
	else:
		print("Installing bench...")
		run_command("pip3 install frappe-bench")
		print_colored("✓ Bench installed successfully", Colors.GREEN)
	
	print()


def setup_bench_directory(bench_dir):
	"""Initialize bench directory."""
	print_colored("Step 2: Setting up bench directory...", Colors.YELLOW)
	
	bench_path = Path(bench_dir)
	
	if bench_path.exists():
		print_colored(f"Bench directory already exists at {bench_dir}", Colors.YELLOW)
		response = input("Do you want to use existing bench? (y/n): ")
		if response.lower() != 'y':
			print("Exiting. Please remove the bench directory or set a different BENCH_DIR")
			sys.exit(1)
	else:
		print(f"Initializing bench directory at {bench_dir}...")
		run_command(f"bench init --frappe-branch version-15 --python python3 {bench_dir}")
		print_colored("✓ Bench initialized", Colors.GREEN)
	
	print()
	return bench_path


def install_app(bench_dir, app_name, app_source=None):
	"""Install SLCM app in bench."""
	print_colored("Step 3: Installing SLCM app...", Colors.YELLOW)
	
	bench_path = Path(bench_dir)
	apps_dir = bench_path / "apps"
	app_dir = apps_dir / app_name
	
	# Determine app source
	if app_source is None:
		# Try to use current directory
		current_dir = Path(__file__).parent.absolute()
		if (current_dir / "setup.py").exists() or (current_dir / "pyproject.toml").exists():
			app_source = current_dir
	
	if app_dir.exists():
		print_colored("App already exists. Updating...", Colors.YELLOW)
		if (app_dir / ".git").exists():
			os.chdir(app_dir)
			run_command("git pull", check=False)
			os.chdir(bench_path)
	else:
		if app_source and Path(app_source).exists():
			print(f"Copying app from {app_source}...")
			if app_dir.exists():
				shutil.rmtree(app_dir)
			shutil.copytree(app_source, app_dir, ignore=shutil.ignore_patterns('.git', '__pycache__', '*.pyc'))
			print_colored("✓ App copied", Colors.GREEN)
		else:
			# Try to get app
			run_command(f"cd {bench_dir} && bench get-app {app_name} .", check=False)
	
	# Add app to bench
	os.chdir(bench_path)
	run_command(f"bench get-app {app_name} apps/{app_name}", check=False)
	print_colored("✓ App installed", Colors.GREEN)
	print()


def create_site(bench_dir, site_name, mariadb_root_password, admin_password):
	"""Create Frappe site."""
	print_colored("Step 4: Creating site...", Colors.YELLOW)
	
	os.chdir(bench_dir)
	
	# Check if site exists
	check_cmd = f"bench --site {site_name} list-apps"
	if run_command(check_cmd, check=False, capture_output=True):
		print_colored(f"Site {site_name} already exists", Colors.YELLOW)
		response = input("Do you want to recreate it? (y/n): ")
		if response.lower() == 'y':
			run_command(f"bench drop-site {site_name} --force --no-backup")
			run_command(
				f"bench new-site {site_name} "
				f"--mariadb-root-password {mariadb_root_password} "
				f"--admin-password {admin_password} "
				f"--no-mariadb-socket"
			)
			print_colored("✓ Site recreated", Colors.GREEN)
		else:
			print_colored("✓ Using existing site", Colors.GREEN)
	else:
		run_command(
			f"bench new-site {site_name} "
			f"--mariadb-root-password {mariadb_root_password} "
			f"--admin-password {admin_password} "
			f"--no-mariadb-socket"
		)
		print_colored("✓ Site created", Colors.GREEN)
	
	print()


def install_app_in_site(bench_dir, site_name, app_name):
	"""Install app in site."""
	print_colored("Step 5: Installing app in site...", Colors.YELLOW)
	
	os.chdir(bench_dir)
	run_command(f"bench --site {site_name} install-app {app_name}")
	print_colored("✓ App installed in site", Colors.GREEN)
	print()


def setup_permissions(bench_dir, site_name):
	"""Set up role-based permissions."""
	print_colored("Step 6: Setting up permissions...", Colors.YELLOW)
	
	os.chdir(bench_dir)
	
	permissions_script = """
from slcm.slcm.utils.permissions import setup_permissions
setup_permissions()
print("Permissions setup completed!")
"""
	
	run_command(f'bench --site {site_name} console', input=permissions_script.encode())
	print_colored("✓ Permissions configured", Colors.GREEN)
	print()


def build_assets(bench_dir, app_name):
	"""Build frontend assets."""
	print_colored("Step 7: Building assets...", Colors.YELLOW)
	
	os.chdir(bench_dir)
	run_command(f"bench build --app {app_name}")
	print_colored("✓ Assets built", Colors.GREEN)
	print()


def main():
	"""Main setup function."""
	print_colored("=" * 40, Colors.BLUE)
	print_colored("  SLCM Setup Script", Colors.BLUE)
	print_colored("=" * 40, Colors.BLUE)
	print()
	
	# Configuration
	bench_dir = os.environ.get("BENCH_DIR", str(Path.home() / "bench"))
	app_name = "slcm"
	site_name = os.environ.get("SITE_NAME", "slcm.localhost")
	mariadb_root_password = os.environ.get("MARIADB_ROOT_PASSWORD", "admin")
	admin_password = os.environ.get("ADMIN_PASSWORD", "admin")
	
	# Allow override via command line
	if len(sys.argv) > 1:
		site_name = sys.argv[1]
	if len(sys.argv) > 2:
		admin_password = sys.argv[2]
	
	# Run setup steps
	check_prerequisites()
	install_bench()
	bench_path = setup_bench_directory(bench_dir)
	install_app(bench_dir, app_name)
	create_site(bench_dir, site_name, mariadb_root_password, admin_password)
	install_app_in_site(bench_dir, site_name, app_name)
	setup_permissions(bench_dir, site_name)
	build_assets(bench_dir, app_name)
	
	# Summary
	print_colored("=" * 40, Colors.BLUE)
	print_colored("Setup completed successfully!", Colors.GREEN)
	print_colored("=" * 40, Colors.BLUE)
	print()
	print(f"Bench Directory: {Colors.GREEN}{bench_dir}{Colors.NC}")
	print(f"Site Name: {Colors.GREEN}{site_name}{Colors.NC}")
	print(f"Admin Password: {Colors.GREEN}{admin_password}{Colors.NC}")
	print()
	print_colored("Next steps:", Colors.YELLOW)
	print(f"1. Start the development server:")
	print(f"   {Colors.BLUE}cd {bench_dir}{Colors.NC}")
	print(f"   {Colors.BLUE}bench start{Colors.NC}")
	print()
	print(f"2. Access the site:")
	print(f"   {Colors.BLUE}http://{site_name}:8000{Colors.NC}")
	print()
	print(f"3. Login with:")
	print(f"   Username: {Colors.GREEN}Administrator{Colors.NC}")
	print(f"   Password: {Colors.GREEN}{admin_password}{Colors.NC}")
	print()
	print(f"4. Configure initial data (see SETUP_GUIDE.md)")


if __name__ == "__main__":
	main()

