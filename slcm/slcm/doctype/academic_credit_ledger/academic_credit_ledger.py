# Copyright (c) 2025, Nishanth and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime, today


class AcademicCreditLedger(Document):
	"""Academic Credit Ledger - tracks all credits earned by students (CBCS compliant)."""

	def validate(self):
		"""Validate credit ledger entry."""
		# Calculate grade points if grade is provided
		if self.grade and not self.grade_points:
			self.grade_points = self.calculate_grade_points(self.grade)

		# Set credits earned based on status
		if self.status == "Passed" and not self.credits_earned:
			# Get credits from course
			if self.course:
				course = frappe.get_doc("Course", self.course)
				self.credits_earned = course.credit_value or 0
				self.credits_registered = course.credit_value or 0
		elif self.status in ["Failed", "Incomplete", "Withdrawn"]:
			self.credits_earned = 0

		# Set metadata
		if self.is_new():
			self.created_date = today()
		self.last_updated = now_datetime()

	def calculate_grade_points(self, grade: str) -> float:
		"""Calculate grade points based on grade."""
		grade_point_map = {
			"A+": 10.0,
			"A": 9.0,
			"B+": 8.0,
			"B": 7.0,
			"C+": 6.0,
			"C": 5.0,
			"D": 4.0,
			"F": 0.0,
		}
		return grade_point_map.get(grade.upper(), 0.0)

	def on_update(self):
		"""Update student term summary when credit ledger is updated."""
		if self.student and self.academic_year and self.term_name:
			self.update_term_summary()

	def update_term_summary(self):
		"""Create or update Student Term Summary."""
		# Get all credits for this student, term
		ledger_entries = frappe.get_all(
			"Academic Credit Ledger",
			filters={
				"student": self.student,
				"academic_year": self.academic_year,
				"term_name": self.term_name,
			},
			fields=[
				"credits_registered",
				"credits_earned",
				"grade_points",
				"status",
			],
		)

		total_credits_registered = sum(entry.credits_registered or 0 for entry in ledger_entries)
		total_credits_earned = sum(entry.credits_earned or 0 for entry in ledger_entries)

		# Calculate GPA
		total_grade_points = 0.0
		total_credits_for_gpa = 0.0

		for entry in ledger_entries:
			if entry.status == "Passed" and entry.grade_points:
				total_grade_points += entry.grade_points * (entry.credits_earned or 0)
				total_credits_for_gpa += entry.credits_earned or 0

		gpa = (total_grade_points / total_credits_for_gpa) if total_credits_for_gpa > 0 else 0.0

		# Find or create term summary
		term_summary_name = frappe.db.get_value(
			"Student Term Summary",
			{
				"student": self.student,
				"academic_year": self.academic_year,
				"term_name": self.term_name,
			},
		)

		if term_summary_name:
			term_summary = frappe.get_doc("Student Term Summary", term_summary_name)
		else:
			term_summary = frappe.new_doc("Student Term Summary")
			term_summary.student = self.student
			term_summary.academic_year = self.academic_year
			term_summary.term_name = self.term_name
			term_summary.program = self.program

		term_summary.total_credits_registered = total_credits_registered
		term_summary.total_credits_earned = total_credits_earned
		term_summary.term_gpa = gpa
		term_summary.save(ignore_permissions=True)
