# Copyright (c) 2025, Nishanth and contributors
# For license information, please see license.txt

"""
Role-based permissions setup for SLCM.

This module defines standard permissions for all roles in the SLCM system.
Run this after installing the app to set up role-based access control.
"""

import frappe


# Define roles and their permissions
ROLE_PERMISSIONS = {
	"Student": {
		"read": [
			"Student Master",
			"Student Enrollment",
			"Student Enrollment Course",
			"Course Offering",
			"Course",
			"Attendance Summary",
			"Student Attendance",
			"Exam Schedule",
			"Exam Candidate",
			"Exam Result",
			"Academic Credit Ledger",
			"Student Term Summary",
			"Transcript",
			"Student Leave Applications",
			"Student RFID Card",
			"Placement Opportunity",
			"Placement Application",
			"Placement Offer",
		],
		"write": [
			"Student Leave Applications",
			"Placement Application",
			"Transcript",  # Can request transcripts
		],
		"create": [
			"Student Leave Applications",
			"Placement Application",
			"Transcript",
		],
	},
	"Registrar": {
		"read": [
			"Student Master",
			"Student Registration",
			"Student Enrollment",
			"Student Enrollment Course",
			"Academic Credit Ledger",
			"Student Term Summary",
			"Transcript",
			"Program",
			"Course",
			"Course Offering",
		],
		"write": [
			"Student Master",
			"Student Registration",
			"Student Enrollment",
			"Academic Credit Ledger",
			"Student Term Summary",
			"Transcript",
		],
		"create": [
			"Student Registration",
			"Student Enrollment",
			"Academic Credit Ledger",
			"Student Term Summary",
			"Transcript",
		],
		"delete": [
			"Student Enrollment",
		],
	},
	"Academic Administrator": {
		"read": [
			"Student Master",
			"Student Enrollment",
			"Program",
			"Course",
			"Course Offering",
			"Course Master",
			"Academic Credit Ledger",
			"Student Term Summary",
		],
		"write": [
			"Program",
			"Course",
			"Course Offering",
			"Course Master",
			"Student Enrollment",
		],
		"create": [
			"Program",
			"Course",
			"Course Offering",
			"Course Master",
			"Student Enrollment",
		],
	},
	"Examination Officer": {
		"read": [
			"Examination",
			"Exam Schedule",
			"Exam Candidate",
			"Exam Result",
			"Attendance Summary",
			"Student Master",
			"Course Offering",
		],
		"write": [
			"Examination",
			"Exam Schedule",
			"Exam Candidate",
			"Exam Result",
		],
		"create": [
			"Examination",
			"Exam Schedule",
			"Exam Candidate",
			"Exam Result",
		],
		"delete": [
			"Examination",
			"Exam Schedule",
		],
	},
	"Examination Administrator": {
		"read": [
			"Examination",
			"Exam Schedule",
			"Exam Candidate",
			"Exam Result",
			"Attendance Summary",
			"Student Master",
		],
		"write": [
			"Examination",
			"Exam Schedule",
			"Exam Candidate",
			"Exam Result",
		],
		"create": [
			"Examination",
			"Exam Schedule",
			"Exam Candidate",
			"Exam Result",
		],
		"delete": [
			"Examination",
			"Exam Schedule",
			"Exam Result",
		],
	},
	"Admissions Officer": {
		"read": [
			"Student Master",
			"Student Registration",
			"Program",
			"Examination",  # For admission tests
			"Exam Schedule",  # For interviews
		],
		"write": [
			"Student Master",
			"Student Registration",
		],
		"create": [
			"Student Master",
			"Student Registration",
		],
	},
	"Admissions Administrator": {
		"read": [
			"Student Master",
			"Student Registration",
			"Program",
		],
		"write": [
			"Student Master",
			"Student Registration",
		],
		"create": [
			"Student Master",
			"Student Registration",
		],
		"delete": [
			"Student Registration",
		],
	},
	"Scholarship Officer": {
		"read": [
			"Student Master",
			"Student Registration",
		],
		"write": [
			"Student Master",
		],
	},
	"Scholarship Administrator": {
		"read": [
			"Student Master",
			"Student Registration",
		],
		"write": [
			"Student Master",
		],
	},
	"Hostel Administrator": {
		"read": [
			"Student Master",
			"Room",
			"Student Leave Applications",
			"Student RFID Card",
			"Attendance Log",
		],
		"write": [
			"Room",
			"Student Leave Applications",
			"Student RFID Card",
		],
		"create": [
			"Room",
			"Student Leave Applications",
		],
	},
	"Residence Officer": {
		"read": [
			"Student Master",
			"Room",
			"Student Leave Applications",
			"Attendance Log",
		],
		"write": [
			"Student Leave Applications",
		],
	},
	"Wellness Officer": {
		"read": [
			"Student Master",
			"Student Enrollment",
			"Course Schedule",
		],
		"write": [
			"Student Master",
		],
	},
	"Counsellor": {
		"read": [
			"Student Master",
			"Student Enrollment",
		],
		"write": [
			"Student Master",
		],
	},
	"Health Officer": {
		"read": [
			"Student Master",
		],
		"write": [
			"Student Master",
		],
	},
	"Placement Officer": {
		"read": [
			"Student Master",
			"Student Placement Profile",
			"Company",
			"Company Contact",
			"Company Interaction",
			"Placement Opportunity",
			"Placement Application",
			"Placement Event",
			"Placement Offer",
			"Internship Record",
		],
		"write": [
			"Company",
			"Company Contact",
			"Company Interaction",
			"Placement Opportunity",
			"Placement Application",
			"Placement Event",
			"Placement Offer",
			"Internship Record",
		],
		"create": [
			"Company",
			"Company Contact",
			"Company Interaction",
			"Placement Opportunity",
			"Placement Event",
			"Placement Offer",
		],
	},
	"Faculty": {
		"read": [
			"Course Offering",
			"Course",
			"Student Enrollment Course",
			"Student Attendance",
			"Attendance Summary",
			"Student Master",
			"Exam Schedule",
			"Exam Candidate",
			"Exam Result",
		],
		"write": [
			"Student Attendance",
			"Exam Result",
		],
		"create": [
			"Student Attendance",
			"Exam Result",
		],
	},
}


def setup_permissions():
	"""Set up role-based permissions for all doctypes."""
	for role, permissions in ROLE_PERMISSIONS.items():
		# Ensure role exists
		if not frappe.db.exists("Role", role):
			frappe.get_doc({"doctype": "Role", "role_name": role}).insert()

		# Set permissions for each doctype
		for permission_type in ["read", "write", "create", "delete"]:
			doctypes = permissions.get(permission_type, [])
			for doctype in doctypes:
				# Check if permission already exists
				existing = frappe.db.exists(
					"Custom DocPerm",
					{
						"parent": doctype,
						"role": role,
						"permtype": permission_type,
					},
				)

				if not existing:
					# Get or create custom permissions
					try:
						doc = frappe.get_doc("DocType", doctype)
						doc.append(
							"permissions",
							{
								"role": role,
								permission_type: 1,
							},
						)
						doc.save()
					except Exception as e:
						frappe.log_error(f"Error setting permission for {doctype}: {str(e)}")

	frappe.msgprint("Permissions setup completed!")


def get_student_permissions():
	"""Get field-level permissions for students."""
	return {
		"Student Master": {
			"hidden_fields": [
				"financial_status",
				"internal_notes",
				"admin_remarks",
			],
		},
		"Student Enrollment": {
			"read_only_fields": [
				"program",
				"academic_year",
				"term_name",
			],
		},
		"Academic Credit Ledger": {
			"read_only_fields": [
				"grade_points",
				"credits_earned",
				"status",
			],
		},
	}


if __name__ == "__main__":
	setup_permissions()

