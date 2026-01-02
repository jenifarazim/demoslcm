# Copyright (c) 2025, Nishanth and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe import _


class StudentEnrollment(Document):
	"""Student Enrollment for a term - handles Student Course Enrolment (SCE)."""

	def validate(self):
		"""Validate enrollment data and course selections."""
		# Check for duplicate enrollment
		if not self.is_new():
			return

		existing = frappe.db.exists(
			"Student Enrollment",
			{
				"student": self.student,
				"cohort": self.cohort,
				"academic_year": self.academic_year,
				"term_name": self.term_name,
				"docstatus": ["!=", 2],  # Not cancelled
			},
		)

		if existing and existing != self.name:
			frappe.throw(
				_("Student {0} is already enrolled in Cohort {1} for Term {2}").format(
					self.student, self.cohort, self.term_name
				)
			)

		# Validate course selections
		if hasattr(self, "table_hxbo") and self.table_hxbo:
			self.validate_course_selections()

	def validate_course_selections(self):
		"""Validate that selected courses are valid for this program/term."""
		if not self.program or not self.cohort:
			return

		# Get available course offerings for this cohort and term
		available_offerings = frappe.get_all(
			"Course Offering",
			filters={
				"program": self.program,
				"cohort": self.cohort,
				"academic_year": self.academic_year,
				"term_name": self.term_name,
				"status": "Open",
			},
			fields=["course_title", "name"],
		)

		offering_courses = {off["course_title"]: off["name"] for off in available_offerings}

		# Validate each course in enrollment
		for course_row in self.table_hxbo:
			if course_row.course:
				# Check if course offering exists
				if course_row.course not in offering_courses:
					frappe.throw(
						_(
							"Course {0} is not available as an open offering for this term"
						).format(course_row.course)
					)

	def on_submit(self):
		"""Create Course Enrollment records for each selected course."""
		if hasattr(self, "table_hxbo") and self.table_hxbo:
			self.create_course_enrollments()

	def create_course_enrollments(self):
		"""Create Student Enrollment Course records linking to Course Offerings."""
		# Get available course offerings
		available_offerings = frappe.get_all(
			"Course Offering",
			filters={
				"program": self.program,
				"cohort": self.cohort,
				"academic_year": self.academic_year,
				"term_name": self.term_name,
			},
			fields=["course_title", "name"],
		)

		offering_map = {off["course_title"]: off["name"] for off in available_offerings}

		# Clear existing enrollments if resubmitting
		if hasattr(self, "enrolled_courses_table"):
			self.enrolled_courses_table = []

		# Create enrollment course records
		for course_row in self.table_hxbo:
			if course_row.course and course_row.course in offering_map:
				course_offering = offering_map[course_row.course]

				# Get course details
				course_offering_doc = frappe.get_doc("Course Offering", course_offering)
				course_doc = frappe.get_doc("Course", course_row.course)

				# Add to enrolled courses table
				self.append(
					"enrolled_courses_table",
					{
						"course_offering": course_offering,
						"course": course_row.course,
						"credits": course_doc.credit_value or 0,
						"status": "Enrolled",
					},
				)

	def on_cancel(self):
		"""Cancel related course enrollments."""
		# Update status of enrolled courses table
		if hasattr(self, "enrolled_courses_table") and self.enrolled_courses_table:
			for ec in self.enrolled_courses_table:
				ec.status = "Dropped"
