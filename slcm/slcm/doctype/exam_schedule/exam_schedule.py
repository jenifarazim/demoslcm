# Copyright (c) 2025, Nishanth and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe import _


class ExamSchedule(Document):
	"""Exam Schedule with room and time allocation."""

	def validate(self):
		"""Validate exam schedule data."""
		if self.start_time and self.end_time:
			if self.end_time <= self.start_time:
				frappe.throw(_("End Time must be after Start Time"))

		if self.duration_minutes and self.duration_minutes < 0:
			frappe.throw(_("Duration cannot be negative"))

		# Check for room conflicts
		if self.room and self.exam_date and self.start_time:
			self.check_room_conflicts()

	def check_room_conflicts(self):
		"""Check if room is already booked for this time slot."""
		conflicts = frappe.db.sql(
			"""
			SELECT name, exam_name, start_time, end_time
			FROM `tabExam Schedule`
			WHERE
				room = %(room)s
				AND exam_date = %(exam_date)s
				AND name != %(name)s
				AND status != 'Cancelled'
				AND (
					(start_time <= %(start_time)s AND end_time > %(start_time)s)
					OR (start_time < %(end_time)s AND end_time >= %(end_time)s)
					OR (start_time >= %(start_time)s AND end_time <= %(end_time)s)
				)
			""",
			{
				"room": self.room,
				"exam_date": self.exam_date,
				"start_time": self.start_time,
				"end_time": self.end_time or self.start_time,
				"name": self.name or "",
			},
			as_dict=True,
		)

		if conflicts:
			frappe.throw(
				_("Room {0} is already booked for this time slot").format(self.room)
			)


