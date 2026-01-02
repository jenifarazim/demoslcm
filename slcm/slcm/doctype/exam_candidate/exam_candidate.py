# Copyright (c) 2025, Nishanth and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe import _


class ExamCandidate(Document):
	"""Student registration for an examination."""

	def validate(self):
		"""Validate candidate registration and check eligibility."""
		# Check attendance eligibility
		if self.student and self.course_offering:
			self.check_attendance_eligibility()

		# Validate seat assignment
		if self.seat_number and self.room:
			self.validate_seat_assignment()

	def check_attendance_eligibility(self):
		"""Check and update attendance eligibility from Attendance Summary."""
		attendance_summary = frappe.db.get_value(
			"Attendance Summary",
			{
				"student": self.student,
				"course_offering": self.course_offering,
			},
			["eligible_for_exam", "attendance_percentage"],
			as_dict=True,
		)

		if attendance_summary:
			self.attendance_eligible = attendance_summary.eligible_for_exam or False
			self.attendance_percentage = attendance_summary.attendance_percentage or 0.0
		else:
			self.attendance_eligible = False
			self.attendance_percentage = 0.0

		# Prevent registration if not eligible
		if not self.attendance_eligible and self.status == "Registered":
			frappe.throw(
				_(
					"Student {0} is not eligible for exam due to insufficient attendance ({1}%)"
				).format(self.student_name, self.attendance_percentage)
			)

	def validate_seat_assignment(self):
		"""Check if seat number is already assigned in the same room and exam schedule."""
		if not self.exam_schedule:
			return

		conflicts = frappe.db.exists(
			"Exam Candidate",
			{
				"exam_schedule": self.exam_schedule,
				"room": self.room,
				"seat_number": self.seat_number,
				"name": ["!=", self.name or ""],
			},
		)

		if conflicts:
			frappe.throw(
				_("Seat {0} in Room {1} is already assigned").format(
					self.seat_number, self.room
				)
			)

	def on_update(self):
		"""Update exam schedule attendance when candidate status changes."""
		if self.attendance_status and self.exam_schedule:
			# Update exam schedule with attendance count
			schedule = frappe.get_doc("Exam Schedule", self.exam_schedule)
			# This can trigger recalculation of attendance stats if needed
			schedule.save(ignore_permissions=True)


