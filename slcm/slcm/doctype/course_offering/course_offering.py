# Copyright (c) 2025, Nishanth and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe import _


class CourseOffering(Document):
	"""Course Offering for a specific program, cohort, and term."""

	def validate(self):
		"""Validate course offering data."""
		# Validate that course belongs to the program
		if self.course_title and self.program:
			self.validate_course_in_program()

		# Validate maximum students
		if self.maximum_students and self.maximum_students < 1:
			frappe.throw(_("Maximum Students must be at least 1"))

		# Check enrollment count if status is being changed to Closed
		if self.status == "Closed" and self.maximum_students:
			current_enrollments = self.get_current_enrollment_count()
			if current_enrollments > self.maximum_students:
				frappe.throw(
					_("Cannot close offering: {0} students enrolled, maximum is {1}").format(
						current_enrollments, self.maximum_students
					)
				)

	def validate_course_in_program(self):
		"""Ensure the course is part of the program's curriculum."""
		# Check if course exists in Program Enrollment Course table
		program_courses = frappe.get_all(
			"Program Enrollment Course",
			filters={"parent": self.program, "course": self.course_title},
			fields=["course"],
		)

		if not program_courses:
			# Also check Program Course table (alternative structure)
			program_courses = frappe.get_all(
				"Program Course",
				filters={"parent": self.program, "course": self.course_title},
				fields=["course"],
			)

		if not program_courses:
			frappe.throw(
				_("Course {0} is not part of Program {1}").format(
					self.course_title, self.program
				)
			)

	def get_current_enrollment_count(self):
		"""Get current number of enrolled students for this offering."""
		return frappe.db.count(
			"Student Enrollment Course",
			{
				"course_offering": self.name,
				"status": "Enrolled",
			},
		)

	def on_update(self):
		"""Update status based on enrollment capacity."""
		if self.maximum_students:
			current_enrollments = self.get_current_enrollment_count()
			if current_enrollments >= self.maximum_students and self.status == "Open":
				self.status = "Closed"
				frappe.msgprint(
					_("Course Offering automatically closed: enrollment capacity reached")
				)
