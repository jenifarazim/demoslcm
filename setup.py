"""
Setup script for SLCM (Student Life Cycle Management) Frappe App.

This setup.py is provided for compatibility. The app primarily uses pyproject.toml
for modern Python packaging standards.
"""

from setuptools import setup, find_packages
import os

# Read version from __init__.py
version = "0.0.1"
init_path = os.path.join(os.path.dirname(__file__), "slcm", "__init__.py")
if os.path.exists(init_path):
	with open(init_path, "r") as f:
		for line in f:
			if line.startswith("__version__"):
				version = line.split("=")[1].strip().strip('"').strip("'")
				break

# Read README
readme = ""
readme_path = os.path.join(os.path.dirname(__file__), "README.md")
if os.path.exists(readme_path):
	with open(readme_path, "r", encoding="utf-8") as f:
		readme = f.read()

setup(
	name="slcm",
	version=version,
	description="Student Life Cycle Management System for Azim Premji Foundation",
	long_description=readme,
	long_description_content_type="text/markdown",
	author="Nishanth",
	author_email="nishanth.a@azimpremjifoundation.org",
	license="MIT",
	packages=find_packages(),
	zip_safe=False,
	include_package_data=True,
	install_requires=[
		# Frappe dependencies are managed by bench
		# Add any additional dependencies here if needed
	],
	python_requires=">=3.10",
	classifiers=[
		"Development Status :: 4 - Beta",
		"Environment :: Web Environment",
		"Framework :: Frappe",
		"Intended Audience :: Education",
		"License :: OSI Approved :: MIT License",
		"Operating System :: OS Independent",
		"Programming Language :: Python",
		"Programming Language :: Python :: 3",
		"Programming Language :: Python :: 3.10",
		"Programming Language :: Python :: 3.11",
		"Programming Language :: Python :: 3.12",
		"Topic :: Education",
	],
)

