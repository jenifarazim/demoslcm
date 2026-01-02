# Copyright (c) 2025, Nishanth and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe import _


class ExamResult(Document):
	"""Exam Results for a course offering."""

	def validate(self):
		"""Validate exam result data."""
		if hasattr(self, "results_table") and self.results_table:
			for result_item in self.results_table:
				if result_item.marks_obtained and self.total_marks:
					if result_item.marks_obtained > self.total_marks:
						frappe.throw(
							_(
								"Marks Obtained ({0}) cannot exceed Total Marks ({1}) for student {2}"
							).format(
								result_item.marks_obtained,
								self.total_marks,
								result_item.student_name,
							)
						)

	def on_update(self):
		"""Calculate summary statistics and update course enrollments."""
		if hasattr(self, "results_table") and self.results_table:
			self.calculate_summary_statistics()

	def calculate_summary_statistics(self):
		"""Calculate pass/fail statistics."""
		total = len(self.results_table)
		passed = 0
		failed = 0

		for result_item in self.results_table:
			if result_item.marks_obtained is not None:
				if result_item.marks_obtained >= (self.passing_marks or 0):
					passed += 1
				else:
					failed += 1

		self.total_students = total
		self.students_passed = passed
		self.students_failed = failed

		if total > 0:
			self.pass_percentage = (passed / float(total)) * 100.0
		else:
			self.pass_percentage = 0.0

	def on_submit(self):
		"""When results are published, update course enrollments and credit ledger."""
		if self.status == "Published":
			self.update_course_enrollments()
			self.update_academic_credit_ledger()

	def update_course_enrollments(self):
		"""Update Student Enrollment Course with grades."""
		if not hasattr(self, "results_table") or not self.results_table:
			return

		for result_item in self.results_table:
			if result_item.student and result_item.grade:
				# Find the student enrollment course record
				enrollment_course = frappe.db.get_value(
					"Student Enrollment Course",
					{
						"parent": frappe.db.get_value(
							"Student Enrollment",
							{"student": result_item.student, "status": "Enrolled"},
							"name",
							order_by="creation desc",
						),
						"course_offering": self.course_offering,
					},
					"name",
				)

				if enrollment_course:
					# Update with grade (if grade field exists in Student Enrollment Course)
					# For now, we'll update via Academic Credit Ledger
					pass

	def update_academic_credit_ledger(self):
		"""Create/update Academic Credit Ledger entries."""
		if not hasattr(self, "results_table") or not self.results_table:
			return

		# Get course and offering details
		course_offering = frappe.get_doc("Course Offering", self.course_offering)
		course = frappe.get_doc("Course", course_offering.course_title)

		for result_item in self.results_table:
			if result_item.student and result_item.marks_obtained is not None:
				# Get student enrollment to find program and term
				student_enrollment = frappe.db.get_value(
					"Student Enrollment",
					{"student": result_item.student, "status": "Enrolled"},
					["name", "program", "academic_year", "term_name"],
					as_dict=True,
					order_by="creation desc",
				)

				if student_enrollment:
					# Determine pass/fail
					passed = result_item.marks_obtained >= (self.passing_marks or 0)

					# Create or update credit ledger entry
					ledger_entry = frappe.get_doc(
						{
							"doctype": "Academic Credit Ledger",
							"student": result_item.student,
							"program": student_enrollment.program,
							"course": course_offering.course_title,
							"course_offering": self.course_offering,
							"academic_year": student_enrollment.academic_year,
							"term_name": student_enrollment.term_name,
							"examination": self.examination,
							"marks_obtained": result_item.marks_obtained,
							"total_marks": self.total_marks,
							"grade": result_item.grade or self.calculate_grade(result_item.marks_obtained),
							"credits_earned": course.credit_value if passed else 0,
							"status": "Passed" if passed else "Failed",
						}
					)

					# Check if entry already exists
					existing = frappe.db.exists(
						"Academic Credit Ledger",
						{
							"student": result_item.student,
							"course_offering": self.course_offering,
							"examination": self.examination,
						},
					)

					if existing:
						ledger_entry = frappe.get_doc("Academic Credit Ledger", existing)
						ledger_entry.marks_obtained = result_item.marks_obtained
						ledger_entry.grade = result_item.grade or self.calculate_grade(result_item.marks_obtained)
						ledger_entry.credits_earned = course.credit_value if passed else 0
						ledger_entry.status = "Passed" if passed else "Failed"

					ledger_entry.save(ignore_permissions=True)

	def calculate_grade(self, marks_obtained: float) -> str:
		"""Calculate letter grade based on marks."""
		if not self.total_marks:
			return ""

		percentage = (marks_obtained / float(self.total_marks)) * 100.0

		if percentage >= 90:
			return "A+"
		elif percentage >= 80:
			return "A"
		elif percentage >= 70:
			return "B+"
		elif percentage >= 60:
			return "B"
		elif percentage >= 50:
			return "C+"
		elif percentage >= 40:
			return "C"
		else:
			return "F"


