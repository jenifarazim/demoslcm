# Copyright (c) 2025, Nishanth and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime


class StudentTermSummary(Document):
	"""Student Term Summary - aggregates credit and GPA data per term."""

	def on_update(self):
		"""Update cumulative CGPA and graduation status."""
		if self.student and self.program:
			self.update_cumulative_stats()

	def update_cumulative_stats(self):
		"""Calculate cumulative credits and CGPA across all terms."""
		# Get all term summaries for this student
		all_terms = frappe.get_all(
			"Student Term Summary",
			filters={"student": self.student, "program": self.program},
			fields=[
				"total_credits_earned",
				"term_gpa",
				"total_credits_registered",
			],
		)

		cumulative_credits = sum(term.total_credits_earned or 0 for term in all_terms)

		# Calculate CGPA (weighted average)
		total_grade_points = 0.0
		total_credits_for_cgpa = 0.0

		for term in all_terms:
			if term.term_gpa and term.total_credits_earned:
				total_grade_points += term.term_gpa * term.total_credits_earned
				total_credits_for_cgpa += term.total_credits_earned

		cgpa = (total_grade_points / total_credits_for_cgpa) if total_credits_for_cgpa > 0 else 0.0

		# Update all term summaries with cumulative data
		for term_summary in all_terms:
			term_doc = frappe.get_doc("Student Term Summary", term_summary.name)
			term_doc.cumulative_credits_earned = cumulative_credits
			term_doc.cgpa = cgpa

			# Check graduation status
			program = frappe.get_doc("Program", self.program)
			if program.graduation_credits:
				if cumulative_credits >= program.graduation_credits:
					term_doc.graduation_status = "Completed"
				else:
					term_doc.graduation_status = "In Progress"

			term_doc.last_updated = now_datetime()
			term_doc.save(ignore_permissions=True)
