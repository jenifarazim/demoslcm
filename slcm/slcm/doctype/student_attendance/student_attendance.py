# Copyright (c) 2025, Nishanth and contributors
# For license information, please see license.txt

from __future__ import annotations

import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime


class StudentAttendance(Document):
	"""Student-wise attendance for a specific course offering and date.

	This controller is responsible for keeping the `Attendance Summary` DocType
	in sync so that downstream academic workflows (like exam eligibility checks)
	can rely on a single source of truth.
	"""

	def on_submit(self) -> None:
		self.update_attendance_summary()

	def on_cancel(self) -> None:
		self.update_attendance_summary()

	def on_trash(self) -> None:
		self.update_attendance_summary()

	def update_attendance_summary(self) -> None:
		"""Recalculate attendance summary for this student & course offering."""

		if not self.student or not self.course_offer:
			# Nothing to aggregate without both keys
			return

		# Aggregate all submitted attendance records for this student & course
		stats = frappe.db.sql(
			"""
			SELECT
				COUNT(*) AS total_classes,
				SUM(CASE WHEN status = 'Present' THEN 1 ELSE 0 END) AS attended_classes
			FROM `tabStudent Attendance`
			WHERE
				student = %(student)s
				AND course_offer = %(course_offer)s
				AND docstatus = 1
			""",
			{"student": self.student, "course_offer": self.course_offer},
			as_dict=True,
		)

		if not stats:
			return

		total_classes = stats[0].total_classes or 0
		attended_classes = stats[0].attended_classes or 0

		if total_classes <= 0:
			attendance_percentage = 0.0
		else:
			attendance_percentage = (attended_classes / float(total_classes)) * 100.0

		# Fetch or create the corresponding Attendance Summary record
		summary_name = frappe.db.get_value(
			"Attendance Summary",
			{
				"student": self.student,
				"course_offering": self.course_offer,
			},
		)

		if summary_name:
			summary = frappe.get_doc("Attendance Summary", summary_name)
		else:
			summary = frappe.new_doc("Attendance Summary")
			summary.student = self.student
			summary.course_offering = self.course_offer

		# Minimum required percentage is a read-only field in the UI, but we can
		# still set/override it server-side. Default to the DocField default (75)
		# if not already set.
		min_required = summary.minimum_required_percentage or 75

		summary.total_classes = int(total_classes)
		summary.attended_classes = int(attended_classes)
		summary.attendance_percentage = attendance_percentage
		summary.minimum_required_percentage = min_required
		summary.eligible_for_exam = (
			attendance_percentage >= float(min_required) if total_classes > 0 else False
		)
		summary.last_updated = now_datetime()

		# Save without running full validation to avoid circular dependencies
		summary.flags.ignore_validate = True
		summary.save(ignore_permissions=True)

