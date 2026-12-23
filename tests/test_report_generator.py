# ============================================================
# REPORT GENERATOR TESTS
# ============================================================
# This module contains automated tests for report_generator.py.
#
# The tests verify that the report generator correctly:
#
# - Formats normal values
# - Adds percentage formatting to Usage values
# - Processes dictionaries
# - Processes lists
# - Processes nested dictionaries and lists
# - Creates a report file
# - Includes the generated timestamp
# - Includes diagnostic sections
# - Returns the generated report filename
#
# Temporary directories are used for file-generation tests so
# the real reports directory is not affected by the tests.
# ============================================================


# ============================================================
# TEST MODULE PATH
# ============================================================
# The application modules are stored inside the src directory.
#
# Pytest runs from the project root, so src must be added to
# Python's module search path.
# ============================================================

import sys
from pathlib import Path


sys.path.insert(
    0,
    str(
        Path(__file__).resolve().parent.parent / "src"
    )
)


# ============================================================
# MODULE IMPORTS
# ============================================================
# Import the report-generation functions being tested.
# ============================================================

from report_generator import (
    count_security_risks,
    format_value,
    write_report_data,
    generate_report
)


# ============================================================
# TEST FORMAT VALUE - USAGE
# ============================================================
# Verifies that Usage values receive a percentage sign.
#
# Example:
#
#     46.5
#
# becomes:
#
#     46.5 %
# ============================================================

def test_format_value_usage():

    result = format_value(
        "Usage",
        46.5
    )

    assert result == "46.5 %"


# ============================================================
# TEST FORMAT VALUE - NORMAL VALUE
# ============================================================
# Verifies that normal values are converted to strings without
# additional formatting.
# ============================================================

def test_format_value_normal_value():

    result = format_value(
        "Status",
        "Healthy"
    )

    assert result == "Healthy"


# ============================================================
# TEST COUNT SECURITY RISKS
# ============================================================
# Verifies that High, Medium and Low risk findings are counted
# correctly.
# ============================================================

def test_count_security_risks():

    findings = [

        "Review: [Risk: Medium] Alternative HTTP service",

        "Elevated review: [Risk: High] Remote Desktop Protocol",

        "Elevated review: [Risk: High] VNC",

        "Review: [Risk: Medium] SSH",

        "Routine review: [Risk: Low] Alternative HTTP service"

    ]


    result = count_security_risks(
        findings
    )


    assert result == {
        "High": 2,
        "Medium": 2,
        "Low": 1
    }


# ============================================================
# TEST WRITE REPORT DATA - DICTIONARY
# ============================================================
# Verifies that dictionary information is correctly written
# to the report.
# ============================================================

def test_write_report_data_dictionary():

    information = {
        "Status": "Healthy",
        "Hostname": "Test-PC"
    }


    from io import StringIO

    report = StringIO()


    write_report_data(
        report,
        information
    )


    output = report.getvalue()


    assert "Status: Healthy" in output
    assert "Hostname: Test-PC" in output


# ============================================================
# TEST WRITE REPORT DATA - LIST
# ============================================================
# Verifies that lists containing dictionaries are correctly
# processed.
# ============================================================

def test_write_report_data_list():

    information = [

        {
            "Mount Point": "C:",
            "Usage": 46.5,
            "Status": "Healthy"
        }

    ]


    from io import StringIO

    report = StringIO()


    write_report_data(
        report,
        information
    )


    output = report.getvalue()


    assert "Mount Point: C:" in output
    assert "Usage: 46.5 %" in output
    assert "Status: Healthy" in output


# ============================================================
# TEST WRITE REPORT DATA - NESTED DATA
# ============================================================
# Verifies that nested dictionaries and lists are handled
# correctly.
#
# This is particularly important for System Health because it
# contains multiple levels of nested information.
# ============================================================

def test_write_report_data_nested():

    information = {

        "Disk Health": [

            {
                "Mount Point": "C:",
                "Usage": 46.5,
                "Status": "Healthy"
            }

        ],

        "Firewall Health": {

            "Domain": "Healthy",
            "Private": "Healthy",
            "Public": "Healthy"

        },

        "Overall System Health": "Warning"

    }


    from io import StringIO

    report = StringIO()


    write_report_data(
        report,
        information
    )


    output = report.getvalue()


    assert "Disk Health:" in output
    assert "Mount Point: C:" in output
    assert "Usage: 46.5 %" in output

    assert "Firewall Health:" in output
    assert "Domain: Healthy" in output
    assert "Private: Healthy" in output
    assert "Public: Healthy" in output

    assert "Overall System Health: Warning" in output



# ============================================================
# TEST WRITE REPORT DATA - SECURITY RISK SUMMARY
# ============================================================
# Verifies that:
#
# - High and Medium risk counts are displayed.
# - Individual network findings show their risk levels.
# - Categories and binding types are displayed separately.
# - Address, port, process and recommendation are preserved.
# ============================================================

def test_write_report_data_security_risk_summary():

    information = {

        "Network Exposed Port Findings": [

            "Elevated review: [Risk: High] Remote Desktop Protocol [Category: Remote Access] [Binding: Wildcard] (Address: 0.0.0.0; Port: 3389; Process: svchost.exe) - Check whether remote access is required.",

            "Review: [Risk: Medium] Alternative HTTP service [Category: Web Service] [Binding: Specific Interface] (Address: 192.168.1.10; Port: 8080; Process: TestProcess) - Check whether this service is required.",

            "Elevated review: [Risk: High] VNC [Category: Remote Access] [Binding: Loopback] (Address: 127.0.0.1; Port: 5900; Process: vncserver.exe) - Check whether VNC is required.",

            "Routine review: [Risk: Low] Alternative HTTP service [Category: Web Service] [Binding: Wildcard] (Address: 0.0.0.0; Port: 8080; Process: TestProcess) - Check whether this service is required."

        ]

    }


    from io import StringIO

    report = StringIO()


    write_report_data(
        report,
        information
    )


    output = report.getvalue()


    # --------------------------------------------------------
    # VERIFY SECURITY RISK SUMMARY
    # --------------------------------------------------------

    assert "High Risk: 2 (50.0%)" in output
    assert "Medium Risk: 1 (25.0%)" in output
    assert "Low Risk: 1 (25.0%)" in output
    assert "Total Findings: 4" in output


    # --------------------------------------------------------
    # VERIFY INDIVIDUAL FINDING DETAILS
    # --------------------------------------------------------

    assert "Risk Level: High" in output
    assert "Risk Level: Medium" in output
    assert "Risk Level: Low" in output

    assert "Service: Remote Desktop Protocol" in output
    assert "Category: Remote Access" in output
    assert "Binding Type: Wildcard" in output

    assert "Address: 0.0.0.0" in output
    assert "Port: 3389" in output
    assert "Process: svchost.exe" in output

    assert "Check whether remote access is required." in output

    # --------------------------------------------------------
    # VERIFY RISK DISTRIBUTION BARS
    # --------------------------------------------------------

    assert "Risk Distribution:" in output
    assert "High:   [##########          ] 50.0%" in output
    assert "Medium: [#####               ] 25.0%" in output
    assert "Low:    [#####               ] 25.0%" in output


# ============================================================
# TEST WRITE REPORT DATA - EMPTY SECURITY RISK SUMMARY
# ============================================================
# Verifies that:
#
# - An empty findings list produces zero High risks.
# - An empty findings list produces zero Medium risks.
# - An empty findings list produces zero Low risks.
# - All percentages are displayed as 0.0%.
# - No division-by-zero error occurs.
# ============================================================

def test_write_report_data_empty_security_risk_summary():

    information = {
        "Network Exposed Port Findings": []
    }

    from io import StringIO

    report = StringIO()

    write_report_data(
        report,
        information
    )

    output = report.getvalue()

    # --------------------------------------------------------
    # VERIFY EMPTY SECURITY RISK SUMMARY
    # --------------------------------------------------------

    assert "Security Risk Summary:" in output
    assert "High Risk: 0 (0.0%)" in output
    assert "Medium Risk: 0 (0.0%)" in output
    assert "Low Risk: 0 (0.0%)" in output


# ============================================================
# TEST GENERATE REPORT
# ============================================================
# Verifies that generate_report():
#
# - Creates the report
# - Returns a filename
# - Creates the file
# - Writes the expected report contents
#
# tmp_path is provided by pytest and gives the test a temporary
# directory that is automatically cleaned up afterwards.
# ============================================================

def test_generate_report(
    tmp_path,
    monkeypatch
):

    # --------------------------------------------------------
    # Change the working directory to pytest's temporary
    # directory.
    #
    # This prevents the test from creating files inside the
    # real project reports directory.
    # --------------------------------------------------------

    monkeypatch.chdir(
        tmp_path
    )


    report_data = {

        "System Information": {

            "Operating System": "Windows",
            "Hostname": "Test-PC"

        },

        "Disk Usage": [

            {

                "Mount Point": "C:",
                "Usage": 46.5,
                "Status": "Healthy"

            }

        ]

    }


    # --------------------------------------------------------
    # Generate the report.
    # --------------------------------------------------------

    filename = generate_report(
        report_data
    )


    # --------------------------------------------------------
    # Verify that a filename was returned.
    # --------------------------------------------------------

    assert filename is not None


    # --------------------------------------------------------
    # Convert the returned filename into a Path object.
    # --------------------------------------------------------

    report_path = Path(
        filename
    )


    # --------------------------------------------------------
    # Verify that the report file exists.
    # --------------------------------------------------------

    assert report_path.exists()


    # --------------------------------------------------------
    # Read the generated report.
    # --------------------------------------------------------

    report_contents = report_path.read_text(
        encoding="utf-8"
    )


    # --------------------------------------------------------
    # Verify the report header.
    # --------------------------------------------------------

    assert (
        "TECHASSIST"
        in report_contents
    )

    assert (
        "DIAGNOSTIC REPORT"
        in report_contents
    )

    assert (
        "Version: 1.0.0"
        in report_contents
    )


    # --------------------------------------------------------
    # Verify the timestamp is present.
    # --------------------------------------------------------

    assert (
        "Generated:"
        in report_contents
    )


    # --------------------------------------------------------
    # Verify diagnostic sections.
    # --------------------------------------------------------

    assert (
        "SYSTEM INFORMATION"
        in report_contents
    )

    assert (
        "DISK USAGE"
        in report_contents
    )


    # --------------------------------------------------------
    # Verify diagnostic information.
    # --------------------------------------------------------

    assert (
        "Operating System: Windows"
        in report_contents
    )

    assert (
        "Hostname: Test-PC"
        in report_contents
    )


    # --------------------------------------------------------
    # Verify the important percentage formatting.
    # --------------------------------------------------------

    assert (
        "Usage: 46.5 %"
        in report_contents
    )


    # --------------------------------------------------------
    # Verify the report footer.
    # --------------------------------------------------------

    assert (
        "GENERATED BY TECHASSIST"
        in report_contents
    )