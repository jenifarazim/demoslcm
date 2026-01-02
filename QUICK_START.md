# SLCM Quick Start Guide

## Prerequisites

- Python 3.10+
- Node.js 18+
- Git
- MariaDB/MySQL
- pip3

## Quick Setup (5 minutes)

### Step 1: Clone/Download SLCM

```bash
cd /path/to/your/projects
# If using git:
git clone <repository-url> SLCM_V15
cd SLCM_V15

# Or extract the downloaded zip file
```

### Step 2: Run Setup Script

**Option A: Using Bash Script (Linux/Mac)**
```bash
chmod +x setup_slcm.sh
./setup_slcm.sh
```

**Option B: Using Python Script (Cross-platform)**
```bash
chmod +x setup_slcm.py
python3 setup_slcm.py
```

**Option C: Custom Configuration**
```bash
# Set custom values
export BENCH_DIR="$HOME/slcm_bench"
export SITE_NAME="slcm.localhost"
export ADMIN_PASSWORD="your_secure_password"

./setup_slcm.sh
```

### Step 3: Start Development Server

```bash
cd ~/bench  # or your BENCH_DIR
bench start
```

### Step 4: Access the Application

1. Open browser: `http://slcm.localhost:8000`
2. Login with:
   - Username: `Administrator`
   - Password: `admin` (or your custom password)

### Step 5: Initial Configuration

1. **Create Academic Year**
   - Go to: Academic Year → New
   - Example: 2024-25, Start Date: 2024-06-01, End Date: 2025-05-31

2. **Create Academic Term**
   - Go to: Academic Term → New
   - Example: Fall 2024, Start Date: 2024-08-01, End Date: 2024-12-31

3. **Create Department**
   - Go to: Department → New
   - Example: Computer Science

4. **Create Program**
   - Go to: Program → New
   - Set Program Name, Department, Graduation Credits
   - Add Program Courses (Core/Elective)

5. **Create Course Master**
   - Go to: Course Master → New
   - Define canonical course definitions

6. **Create Courses**
   - Go to: Course → New
   - Link to Course Master, set credits, type

7. **Create Cohort**
   - Go to: Cohort → New
   - Link Program, Academic Year, Term

## What the Setup Script Does

1. ✅ Checks prerequisites (Python, Git, Node.js)
2. ✅ Installs/updates Frappe bench
3. ✅ Initializes bench directory
4. ✅ Installs SLCM app
5. ✅ Creates Frappe site
6. ✅ Installs app in site
7. ✅ Sets up role-based permissions
8. ✅ Builds frontend assets

## Troubleshooting

### Script Fails at Bench Installation
```bash
# Install bench manually first
pip3 install frappe-bench
# Then run setup script again
```

### Site Creation Fails
```bash
# Check MariaDB is running
sudo systemctl status mariadb

# Or start it
sudo systemctl start mariadb
```

### Permission Denied
```bash
# Make scripts executable
chmod +x setup_slcm.sh setup_slcm.py
```

### Port Already in Use
```bash
# Change port in site config
bench --site slcm.localhost set-config http_port 8001
```

## Next Steps

After setup, refer to:
- **SETUP_GUIDE.md** - Detailed configuration guide
- **IMPLEMENTATION_SUMMARY.md** - Architecture and features

## Development Commands

```bash
# Start development server
bench start

# Run migrations
bench migrate

# Build assets
bench build

# Clear cache
bench clear-cache

# Console access
bench --site slcm.localhost console

# Create new doctype
bench new-doctype "Doctype Name" --app slcm
```

## Production Deployment

For production deployment, see:
- Frappe documentation: https://frappeframework.com/docs
- Use `bench setup production` for production setup

---

**Need Help?** Check SETUP_GUIDE.md for detailed instructions.

