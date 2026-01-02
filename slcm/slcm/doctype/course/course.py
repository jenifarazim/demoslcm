# Copyright (c) 2025, Nishanth and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Course(Document):
	"""Course instance linked to Course Master for a specific program/term."""

	def validate(self):
		"""Validate course data and sync with Course Master if linked."""
		if self.course_name:
			# Fetch course master details if available
			try:
				course_master = frappe.get_doc("Course Master", self.course_name)
				# Sync default credits if not set
				if not self.credit_value and course_master.default_credits:
					self.credit_value = course_master.default_credits
			except frappe.DoesNotExistError:
				pass

		# Validate credit value
		if self.credit_value and self.credit_value < 0:
			frappe.throw("Credit Value cannot be negative")

		# Ensure course code is set
		if not self.course_code and self.course_name:
			# Try to get from course master
			try:
				course_master = frappe.get_doc("Course Master", self.course_name)
				if course_master.short_code:
					self.course_code = course_master.short_code
			except frappe.DoesNotExistError:
				pass
