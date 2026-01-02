### SLCM

Student Life Cycle Management

### Quick Installation

**Automated Setup (Recommended):**

```bash
# Clone or download the repository
cd SLCM_V15

# Run automated setup script
chmod +x setup_slcm.sh
./setup_slcm.sh

# Or use Python script
python3 setup_slcm.py
```

The setup script will:
- Install/update Frappe bench
- Create bench directory
- Install SLCM app
- Create site
- Set up permissions
- Build assets

**Manual Installation:**

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app slcm /path/to/SLCM_V15
bench install-app slcm
bench migrate
```

For detailed setup instructions, see [QUICK_START.md](QUICK_START.md) or [SETUP_GUIDE.md](SETUP_GUIDE.md).

### Contributing

This app uses `pre-commit` for code formatting and linting. Please [install pre-commit](https://pre-commit.com/#installation) and enable it for this repository:

```bash
cd apps/slcm
pre-commit install
```

Pre-commit is configured to use the following tools for checking and formatting your code:

- ruff
- eslint
- prettier
- pyupgrade

### CI

This app can use GitHub Actions for CI. The following workflows are configured:

- CI: Installs this app and runs unit tests on every push to `develop` branch.
- Linters: Runs [Frappe Semgrep Rules](https://github.com/frappe/semgrep-rules) and [pip-audit](https://pypi.org/project/pip-audit/) on every pull request.


### License

mit
