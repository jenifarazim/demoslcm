# Copyright (c) 2025, Nishanth and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe import _


class Examination(Document):
	"""Centralized Examination management."""

	def validate(self):
		"""Validate examination data."""
		if self.passing_marks and self.total_marks:
			if self.passing_marks > self.total_marks:
				frappe.throw(_("Passing Marks cannot be greater than Total Marks"))

		if self.duration_minutes and self.duration_minutes < 0:
			frappe.throw(_("Duration cannot be negative"))

	def on_submit(self):
		"""When exam is submitted, create exam schedules and candidate registrations."""
		if self.status == "Scheduled":
			self.create_exam_schedules()
			self.create_exam_candidates()

	def create_exam_schedules(self):
		"""Create exam schedule entries for each course."""
		if not hasattr(self, "courses_table") or not self.courses_table:
			return

		for course_row in self.courses_table:
			if course_row.course_offering:
				# Check if schedule already exists
				existing = frappe.db.exists(
					"Exam Schedule",
					{
						"examination": self.name,
						"course_offering": course_row.course_offering,
					},
				)

				if not existing:
					schedule = frappe.get_doc(
						{
							"doctype": "Exam Schedule",
							"examination": self.name,
							"course_offering": course_row.course_offering,
							"exam_date": self.exam_date,
							"duration_minutes": self.duration_minutes,
							"status": "Scheduled",
						}
					)
					schedule.insert(ignore_permissions=True)

	def create_exam_candidates(self):
		"""Create exam candidate registrations based on course enrollments."""
		if not hasattr(self, "courses_table") or not self.courses_table:
			return

		for course_row in self.courses_table:
			if course_row.course_offering:
				# Get all enrolled students for this course offering
				enrolled_students = frappe.get_all(
					"Student Enrollment Course",
					filters={
						"course_offering": course_row.course_offering,
						"status": "Enrolled",
					},
					fields=["parent", "course_offering"],
				)

				for enrollment in enrolled_students:
					# Get student from parent enrollment
					student_enrollment = frappe.get_doc("Student Enrollment", enrollment.parent)
					student = student_enrollment.student

					# Check attendance eligibility
					if not self.is_student_eligible_for_exam(student, course_row.course_offering):
						continue

					# Check if candidate already exists
					existing = frappe.db.exists(
						"Exam Candidate",
						{
							"examination": self.name,
							"student": student,
							"course_offering": course_row.course_offering,
						},
					)

					if not existing:
						candidate = frappe.get_doc(
							{
								"doctype": "Exam Candidate",
								"examination": self.name,
								"student": student,
								"course_offering": course_row.course_offering,
								"status": "Registered",
							}
						)
						candidate.insert(ignore_permissions=True)

	def is_student_eligible_for_exam(self, student: str, course_offering: str) -> bool:
		"""Check if student meets attendance requirements for exam."""
		attendance_summary = frappe.db.get_value(
			"Attendance Summary",
			{
				"student": student,
				"course_offering": course_offering,
			},
			"eligible_for_exam",
		)

		return bool(attendance_summary)


