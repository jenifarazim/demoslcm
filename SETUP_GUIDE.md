# SLCM Setup Guide

## Quick Start

### Option 1: Automated Setup (Recommended)

#### Using Bash Script
```bash
cd /path/to/SLCM_V15
chmod +x setup_slcm.sh
./setup_slcm.sh
```

#### Using Python Script
```bash
cd /path/to/SLCM_V15
chmod +x setup_slcm.py
python3 setup_slcm.py
```

#### Custom Configuration
```bash
# Set environment variables before running
export BENCH_DIR="$HOME/my_bench"
export SITE_NAME="slcm.localhost"
export MARIADB_ROOT_PASSWORD="your_password"
export ADMIN_PASSWORD="your_admin_password"

./setup_slcm.sh
```

### Option 2: Manual Setup

#### 1. Install the App
```bash
cd /path/to/bench
bench get-app slcm /path/to/SLCM_V15
bench install-app slcm
bench migrate
```

### 2. Automated Setup Scripts

The repository includes two setup scripts:

1. **setup_slcm.sh** - Bash script for Linux/Mac
2. **setup_slcm.py** - Python script (cross-platform)

Both scripts will:
- Check prerequisites (Python, Git, Node.js)
- Install/update bench
- Initialize bench directory
- Install SLCM app
- Create site
- Install app in site
- Set up permissions
- Build assets

### 3. Set Up Roles

Create the following roles in Frappe (via UI or script):

**Core Roles:**
- Student
- Registrar
- Academic Administrator
- Examination Officer
- Examination Administrator
- Admissions Officer
- Admissions Administrator
- Scholarship Officer
- Scholarship Administrator
- Hostel Administrator
- Residence Officer
- Wellness Officer
- Counsellor
- Health Officer
- Placement Officer
- Faculty
- System Manager (default)

### 3. Set Up Permissions

Run the permissions setup script:

```python
# In Frappe console or via bench console
from slcm.slcm.utils.permissions import setup_permissions
setup_permissions()
```

Or manually configure permissions via:
- **Setup → Permissions → Role Permissions Manager**

### 4. Configure Workspaces

Workspaces are already created. To assign them to roles:

1. Go to **Workspace List**
2. Edit each workspace
3. Add roles in the "Roles" field
4. Save

**Workspace-Role Mapping:**
- **Student Portal** → Student
- **Academic Administration** → Registrar, Academic Administrator
- **Examinations** → Examination Officer, Examination Administrator
- **Admissions** → Admissions Officer, Admissions Administrator
- **Scholarships** → Scholarship Officer, Scholarship Administrator
- **Residence Management** → Hostel Administrator, Residence Officer
- **Wellness & Counselling** → Wellness Officer, Counsellor, Health Officer
- **Placement** → Placement Officer
- **System Administration** → System Manager, Administrator

### 5. Initial Data Setup

#### Create Academic Years
1. Go to **Academic Year** doctype
2. Create academic years (e.g., 2024-25, 2025-26)

#### Create Academic Terms
1. Go to **Academic Term** doctype
2. Create terms (e.g., Fall 2024, Spring 2025)

#### Create Departments
1. Go to **Department** doctype
2. Create departments (e.g., Computer Science, Mathematics)

#### Create Programs
1. Go to **Program** doctype
2. Create programs with:
   - Program Name
   - Department
   - Graduation Credits required
   - Program Courses (Core/Elective)

#### Create Course Master
1. Go to **Course Master** doctype
2. Create canonical course definitions

#### Create Courses
1. Go to **Course** doctype
2. Link to Course Master
3. Set credit value, course type, status

#### Create Cohorts
1. Go to **Cohort** doctype
2. Link to Program, Academic Year, Term

### 6. User Setup

#### Create Student Users
1. Create User with role "Student"
2. Link to Student Master record
3. Set field-level permissions if needed

#### Create Faculty Users
1. Create User with role "Faculty"
2. Link to Faculty record
3. Assign to Course Offerings

### 7. Workflow Configuration

#### Student Enrollment Workflow
1. **Setup → Workflow**
2. Create workflow for "Student Enrollment"
3. States: Draft → Pending → Approved → Enrolled
4. Assign transitions to appropriate roles

#### Examination Workflow
1. Create workflow for "Examination"
2. States: Draft → Scheduled → In Progress → Completed
3. Create workflow for "Exam Result"
4. States: Draft → Published

#### Transcript Workflow
1. Create workflow for "Transcript"
2. States: Pending → Approved → Generated → Issued

### 8. Integration Setup

#### Email Configuration
1. **Setup → Email Domain**
2. Configure SMTP settings
3. Set up email templates for notifications

#### Payment Gateway
1. **Setup → Payment Gateway**
2. Configure payment gateway credentials
3. Link to Fee payment workflows

#### Biometric Integration
1. Configure API endpoints for biometric system
2. Set up webhook for attendance log import
3. Test RFID card integration

### 9. Testing Checklist

#### Student Enrollment
- [ ] Create student enrollment
- [ ] Select courses from program
- [ ] Validate course availability
- [ ] Check capacity limits
- [ ] Submit enrollment

#### Attendance
- [ ] Mark attendance via RFID/Manual
- [ ] Verify attendance summary calculation
- [ ] Check exam eligibility flag

#### Examinations
- [ ] Create examination
- [ ] Schedule exam with room allocation
- [ ] Register candidates
- [ ] Verify attendance eligibility check
- [ ] Enter results
- [ ] Publish results

#### Credit Tracking
- [ ] Verify credit ledger updates
- [ ] Check term summary calculation
- [ ] Verify GPA/CGPA calculation
- [ ] Test graduation status

#### Transcript
- [ ] Request transcript
- [ ] Approve transcript
- [ ] Generate verification code
- [ ] Download transcript PDF

### 10. Customization

#### Field-Level Permissions
- Configure via **Setup → Customize Form**
- Set field visibility based on roles
- Hide sensitive fields from students

#### Print Formats
- Create print formats for:
  - Hall Ticket
  - Transcript
  - Bonafide Certificate
  - ID Card

#### Reports
- Create custom reports for:
  - Attendance reports
  - Grade reports
  - Credit summary
  - Graduation tracking

## Troubleshooting

### Common Issues

1. **Permissions not working**
   - Clear browser cache
   - Check role assignments
   - Verify Custom DocPerm records

2. **Attendance summary not updating**
   - Check Student Attendance docstatus
   - Verify course_offering link
   - Check for errors in console

3. **Credit ledger not updating**
   - Verify Exam Result status is "Published"
   - Check grade calculation
   - Verify course credit value

4. **Workspace not showing**
   - Check role assignments
   - Verify workspace is not hidden
   - Check user role permissions

## Support

For issues or questions:
- Check IMPLEMENTATION_SUMMARY.md for architecture details
- Review doctype controllers for business logic
- Check Frappe documentation for framework features

---

**Last Updated**: January 2025

