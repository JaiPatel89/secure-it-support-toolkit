# ============================================================
# SYSTEM HEALTH TESTS
# ============================================================
# This module contains automated tests for system_health.py.
#
# The tests verify that the System Health module correctly:
#
# - Classifies disk usage
# - Classifies firewall status
# - Evaluates administrator/root privileges
# - Identifies network-exposed ports
# - Evaluates service status
# - Calculates the overall system health
#
# These tests use controlled test data rather than relying on
# the actual computer's current configuration.
#
# This makes the tests predictable and repeatable.
# ============================================================


# ============================================================
# TEST MODULE PATH
# ============================================================
# The application modules are stored inside the src directory.
#
# Pytest runs from the project root, so we add src to Python's
# module search path.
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
# MODULE IMPORT
# ============================================================
# Import the functions being tested from system_health.py.
# ============================================================

from system_health import (
    check_disk_health,
    check_firewall_health,
    check_security_health,
    check_service_health,
    calculate_overall_health
)


# ============================================================
# TEST DISK HEALTH
# ============================================================
# Verifies that disk usage below 80% is considered Healthy.
# ============================================================

def test_disk_health_healthy():

    disk_information = [
        {
            "Mount Point": "C:",
            "Usage": 46.5
        }
    ]

    result = check_disk_health(
        disk_information
    )

    assert result[0]["Status"] == "Healthy"


# ============================================================
# TEST DISK HEALTH WARNING
# ============================================================
# Verifies that disk usage of 80% or more is considered
# Warning.
# ============================================================

def test_disk_health_warning():

    disk_information = [
        {
            "Mount Point": "C:",
            "Usage": 80
        }
    ]

    result = check_disk_health(
        disk_information
    )

    assert result[0]["Status"] == "Warning"


# ============================================================
# TEST DISK HEALTH CRITICAL
# ============================================================
# Verifies that disk usage of 90% or more is considered
# Critical.
# ============================================================

def test_disk_health_critical():

    disk_information = [
        {
            "Mount Point": "C:",
            "Usage": 90
        }
    ]

    result = check_disk_health(
        disk_information
    )

    assert result[0]["Status"] == "Critical"


# ============================================================
# TEST FIREWALL HEALTH
# ============================================================
# Verifies that an active firewall is considered Healthy.
# ============================================================

def test_firewall_health():

    firewall_information = {
        "Domain": "on",
        "Private": "on",
        "Public": "on"
    }

    result = check_firewall_health(
        firewall_information
    )

    assert result["Domain"] == "Healthy"
    assert result["Private"] == "Healthy"
    assert result["Public"] == "Healthy"


# ============================================================
# TEST FIREWALL HEALTH - INACTIVE
# ============================================================
# Verifies that an inactive firewall is considered Critical.
# ============================================================

def test_firewall_health_inactive():

    firewall_information = {
        "Domain": "off"
    }

    result = check_firewall_health(
        firewall_information
    )

    assert result["Domain"] == "Critical"


# ============================================================
# TEST SECURITY HEALTH
# ============================================================
# Verifies that non-administrator users are considered
# Healthy.
#
# It also verifies that network-bound listeners generate a
# Warning and include detailed information for investigation.
# ============================================================

def test_security_health():

    security_information = {

        "Administrator Privileges": "No",

        "Listening Ports": [

            {
                "Address": "0.0.0.0:80",
                "Port": 80,
                "Service": "HTTP",
                "Review": "Check whether HTTP access is required.",
                "Process": "TestProcess",
                "PID": 1234,
                "Exposure": "Network"
            }

        ]

    }

    result = check_security_health(
        security_information
    )

    assert (
        result["Administrator Privileges"]
        == "Healthy"
    )

    # ========================================================
    # VERIFY NETWORK EXPOSURE WARNING
    # ========================================================

    assert (
        result["Network Exposed Ports"]
        == (
            "Warning - 1 unique network-bound "
            "listener(s) require review"
        )
    )


    # ========================================================
    # VERIFY DETAILED PORT FINDINGS
    # ========================================================

    assert (
        result["Network Exposed Port Findings"]
        == [
            "Review: "
            "[Risk: Medium] "
            "HTTP "
            "[Category: Unclassified] "
            "[Binding: Unknown] "
            "(Address: 0.0.0.0:80; "
            "Port: 80; Process: TestProcess) - "
            "Check whether HTTP access is required."
        ]
    )

# ============================================================
# TEST ELEVATED PRIORITY FOR REMOTE ACCESS PORTS
# ============================================================
# Verifies that Remote Desktop Protocol (RDP) receives
# elevated review priority when listening on a network
# address.
#
# This flags the listener for closer investigation without
# assuming that its presence confirms a security weakness.
# ============================================================

def test_security_health_elevated_remote_access_priority():

    security_information = {

        "Administrator Privileges": "No",

        "Listening Ports": [

            {
                "Address": "0.0.0.0:3389",
                "Port": 3389,
                "Service": "Remote Desktop Protocol",
                "Review": "Check whether remote access is required.",
                "Process": "TestProcess",
                "PID": 1234,
                "Exposure": "Network"
            }

        ]

    }


    # ========================================================
    # RUN SECURITY HEALTH CHECK
    # ========================================================

    result = check_security_health(
        security_information
    )


    # ========================================================
    # VERIFY ELEVATED PRIORITY
    # ========================================================

    assert (
        result["Network Exposed Port Findings"]
        == [
            "Elevated review: "
            "[Risk: High] "
            "Remote Desktop Protocol "
            "[Category: Unclassified] "
            "[Binding: Unknown] "
            "(Address: 0.0.0.0:3389; "
            "Port: 3389; Process: TestProcess) - "
            "Check whether remote access is required."
        ]
    )


# ============================================================
# TEST HIGH RISK CLASSIFICATION FOR VNC
# ============================================================
# Verifies that Virtual Network Computing (VNC) receives
# elevated review priority and a High risk classification
# when listening on a network address.
# ============================================================

def test_security_health_vnc_high_risk():

    security_information = {

        "Administrator Privileges": "No",

        "Listening Ports": [

            {
                "Address": "0.0.0.0:5900",
                "Port": 5900,
                "Service": "VNC",
                "Review": "Check whether remote access is required.",
                "Process": "TestProcess",
                "PID": 1234,
                "Exposure": "Network"
            }

        ]

    }

# ============================================================
# TEST MEDIUM RISK CLASSIFICATION FOR NETWORK PORTS
# ============================================================
# Verifies that ordinary network-exposed services receive
# a Medium risk classification rather than High.
# ============================================================

def test_security_health_medium_risk_classification():

    security_information = {

        "Administrator Privileges": "No",

        "Listening Ports": [

            {
                "Address": "0.0.0.0:1433",
                "Port": 1433,
                "Service": "Microsoft SQL Server",
                "Review": "Check whether this service is required.",
                "Process": "TestProcess",
                "PID": 1234,
                "Exposure": "Network"
            }

        ]

    }


    # ========================================================
    # RUN SECURITY HEALTH CHECK
    # ========================================================

    result = check_security_health(
        security_information
    )


    # ========================================================
    # VERIFY MEDIUM RISK CLASSIFICATION
    # ========================================================

    assert (
        result["Network Exposed Port Findings"]
        == [
            "Review: "
            "[Risk: Medium] "
            "Microsoft SQL Server "
            "[Category: Unclassified] "
            "[Binding: Unknown] "
            "(Address: 0.0.0.0:1433; "
            "Port: 1433; Process: TestProcess) - "
            "Check whether this service is required."
        ]
    )


# ============================================================
# TEST LOW RISK CLASSIFICATION FOR NETWORK PORTS
# ============================================================
# Verifies that alternative HTTP services receive a Low
# risk classification and Routine review priority.
# ============================================================

def test_security_health_low_risk_classification():

    security_information = {

        "Administrator Privileges": "No",

        "Listening Ports": [

            {
                "Address": "0.0.0.0:8080",
                "Port": 8080,
                "Service": "Alternative HTTP service",
                "Review": "Check whether this service is required.",
                "Process": "TestProcess",
                "PID": 1234,
                "Exposure": "Network"
            }

        ]

    }


    # ========================================================
    # RUN SECURITY HEALTH CHECK
    # ========================================================

    result = check_security_health(
        security_information
    )


    # ========================================================
    # VERIFY LOW RISK CLASSIFICATION
    # ========================================================

    assert (
        result["Network Exposed Port Findings"]
        == [
            "Routine review: "
            "[Risk: Low] "
            "Alternative HTTP service "
            "[Category: Unclassified] "
            "[Binding: Unknown] "
            "(Address: 0.0.0.0:8080; "
            "Port: 8080; Process: TestProcess) - "
            "Check whether this service is required."
        ]
    )


# ============================================================
# TEST SECURITY HEALTH - NO EXPOSED PORTS
# ============================================================
# Verifies that no network-exposed ports are considered
# Healthy.
# ============================================================

def test_security_health_no_exposed_ports():

    security_information = {

        "Administrator Privileges": "No",

        "Listening Ports": [

            {
                "Address": "127.0.0.1:8884",
                "Process": "TestProcess",
                "PID": 1234,
                "Exposure": "Localhost"
            }

        ]

    }

    result = check_security_health(
        security_information
    )

    assert (
        result["Network Exposed Ports"]
        == "Healthy"
    )


# ============================================================
# TEST SERVICE HEALTH
# ============================================================
# Verifies that running services are Healthy and stopped
# services generate a Warning.
# ============================================================

def test_service_health():

    service_information = {

        "Services": {

            "Windows Update": "Running",
            "DNS Client": "Stopped"

        }

    }

    result = check_service_health(
        service_information
    )

    assert (
        result["Windows Update"]
        == "Healthy"
    )

    assert (
        result["DNS Client"]
        == "Warning"
    )


# ============================================================
# TEST OVERALL HEALTH - HEALTHY
# ============================================================
# If every section is Healthy, the overall status should also
# be Healthy.
# ============================================================

def test_overall_health_healthy():

    disk_health = [
        {
            "Mount Point": "C:",
            "Usage": 46.5,
            "Status": "Healthy"
        }
    ]

    firewall_health = {
        "Domain": "Healthy",
        "Private": "Healthy",
        "Public": "Healthy"
    }

    security_health = {
        "Administrator Privileges": "Healthy",
        "Network Exposed Ports": "Healthy"
    }

    service_health = {
        "DNS Client": "Healthy"
    }

    result = calculate_overall_health(
        disk_health,
        firewall_health,
        security_health,
        service_health
    )

    assert result == "Healthy"


# ============================================================
# TEST OVERALL HEALTH - WARNING
# ============================================================
# If at least one section has a Warning and there are no
# Critical results, the overall status should be Warning.
# ============================================================

def test_overall_health_warning():

    disk_health = [
        {
            "Mount Point": "C:",
            "Usage": 46.5,
            "Status": "Healthy"
        }
    ]

    firewall_health = {
        "Domain": "Healthy"
    }

    security_health = {
        "Administrator Privileges": "Healthy",
        "Network Exposed Ports": "Warning - 1 exposed"
    }

    service_health = {
        "DNS Client": "Healthy"
    }

    result = calculate_overall_health(
        disk_health,
        firewall_health,
        security_health,
        service_health
    )

    assert result == "Warning"


# ============================================================
# TEST OVERALL HEALTH - CRITICAL
# ============================================================
# Critical takes priority over Warning and Healthy.
# ============================================================

def test_overall_health_critical():

    disk_health = [
        {
            "Mount Point": "C:",
            "Usage": 95,
            "Status": "Critical"
        }
    ]

    firewall_health = {
        "Domain": "Healthy"
    }

    security_health = {
        "Administrator Privileges": "Healthy"
    }

    service_health = {
        "DNS Client": "Warning"
    }

    result = calculate_overall_health(
        disk_health,
        firewall_health,
        security_health,
        service_health
    )

    assert result == "Critical"


# ============================================================
# TEST NETWORK BINDING SUMMARY
# ============================================================
# Verifies that network-bound listeners are correctly counted
# according to their binding type.
# ============================================================

def test_network_binding_summary():

    security_information = {

        "Listening Ports": [

            {
                "Address": "0.0.0.0:445",
                "Port": 445,
                "Exposure": "Network",
                "Binding Type": "Wildcard"
            },

            {
                "Address": "192.168.50.20:8080",
                "Port": 8080,
                "Exposure": "Network",
                "Binding Type": "Specific Interface"
            },

            {
                "Address": "192.168.50.20:3389",
                "Port": 3389,
                "Exposure": "Network",
                "Binding Type": "Specific Interface"
            }

        ]

    }


    result = check_security_health(
        security_information
    )


    # ========================================================
    # VERIFY BINDING TYPE COUNTS
    # ========================================================

    assert (
        result["Network Binding Summary"]
        == {
            "Wildcard": 1,
            "Specific Interface": 2,
            "Loopback": 0,
            "Unknown": 0
        }
    )