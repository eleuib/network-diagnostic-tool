
import socket
import time
import subprocess
import datetime
import os

def check_internet_connection():
    """
    Check internet connectivity and measure connection time.
    """

    try:
        start_time = time.perf_counter()

        with socket.create_connection(
            ("1.1.1.1", 443),
            timeout=5
        ):
            end_time = time.perf_counter()

        latency = (end_time - start_time) * 1000

        return {
            "available": True,
            "latency_ms": latency
        }

    except OSError:
        return {
            "available": False,
            "latency_ms": None
        }


def check_dns_resolution(domain="google.com"):
    """
    Check whether a domain name can be resolved to an IP address.
    """

    try:
        ip_address = socket.gethostbyname(domain)

        return {
            "successful": True,
            "domain": domain,
            "ip_address": ip_address
        }

    except socket.gaierror:
        return {
            "successful": False,
            "domain": domain,
            "ip_address": None
        }

def get_default_gateway():
    """
    Retrieve the default gateway IP address.
    """

    try:
        result = subprocess.run(
            ["ip", "route", "show", "default"],
            capture_output=True,
            text=True,
            check=True
        )

        route = result.stdout.split()
        gateway_index = route.index("via") + 1
        gateway = route[gateway_index]

        return gateway

    except (subprocess.CalledProcessError, ValueError, IndexError):
        return None


def check_gateway_connection():
    """
    Check whether the default gateway responds to an ICMP ping.
    """

    gateway = get_default_gateway()

    if gateway is None:
        return {
            "found": False,
            "gateway": None,
            "available": False
        }

    result = subprocess.run(
        ["ping", "-c", "1", "-W", "2", gateway],
        capture_output=True,
        text=True
    )

    return {
        "found": True,
        "gateway": gateway,
        "available": result.returncode == 0
    }

def check_tcp_port(host, port):
    """
    Check whether a TCP port is open, closed, or times out.

    Returns:
        dict: Host, port, and connection status.
    """

    try:
        with socket.create_connection((host, port), timeout=3):
            status = "OPEN"

    except socket.timeout:
        status = "TIMEOUT"

    except OSError:
        status = "CLOSED"

    return {
        "host": host,
        "port": port,
        "status": status
    }

def measure_latency(host="1.1.1.1", count=5):
    """
    Measure network latency using ICMP ping.

    Returns:
        dict: Latency statistics and packet loss information.
    """

    if not isinstance(count, int) or isinstance(count, bool) or count <= 0:
        raise ValueError("count must be a positive integer")

    latencies = []
    lost_packets = 0

    for attempt in range(count):
        result = subprocess.run(
            ["ping", "-c", "1", "-W", "2", host],
            capture_output=True,
            text=True
        )

        if result.returncode == 0:
            for line in result.stdout.splitlines():
                if "time=" in line:
                    latency_text = line.split("time=")[1]
                    latency = float(latency_text.split()[0])

                    latencies.append(latency)
                    break
            else:
                lost_packets += 1
        else:
            lost_packets += 1

    successful_packets = len(latencies)

    packet_loss = (lost_packets / count) * 100

    if successful_packets > 0:
        minimum = min(latencies)
        maximum = max(latencies)
        average = sum(latencies) / successful_packets
    else:
        minimum = None
        maximum = None
        average = None

    return {
        "host": host,
        "successful_packets": successful_packets,
        "lost_packets": lost_packets,
        "packet_loss": packet_loss,
        "min_latency": minimum,
        "max_latency": maximum,
        "average_latency": average,
        "latencies": latencies
    }


def generate_report(report_content):
    """
    Generate and save a network diagnostic report.

    Returns:
        str or None: Report path if successful, otherwise None.
    """

    try:
        reports_directory = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "reports"
        )

        os.makedirs(reports_directory, exist_ok=True)

        timestamp = datetime.datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        filename = f"diagnostic_report_{timestamp}.txt"

        report_path = os.path.join(
            reports_directory,
            filename
        )

        with open(report_path, "w", encoding="utf-8") as report_file:
            report_file.write(report_content)

        print(f"Diagnostic report saved: {report_path}")

        return report_path

    except OSError as error:
        print(f"Error saving diagnostic report: {error}")
        return None


def run_diagnostics():
    """
    Run all network diagnostic tests and generate a report.
    """

    report_lines = []

    timestamp = datetime.datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    report_lines.append("NETWORK DIAGNOSTIC REPORT")
    report_lines.append("=" * 40)
    report_lines.append(f"Date and time: {timestamp}")
    report_lines.append("")

    # Internet connectivity
    report_lines.append("1. INTERNET CONNECTIVITY")

    internet_result = check_internet_connection()
    internet_status = internet_result["available"]

    if internet_status:
        print("Internet connection: AVAILABLE")
        print(f"Connection time: {internet_result['latency_ms']:.2f} ms")
    else:
        print("Internet connection: UNAVAILABLE")

    report_lines.append(
        f"Status: {'AVAILABLE' if internet_status else 'UNAVAILABLE'}"
    )

    if internet_status:
        report_lines.append(
            f"Connection time: {internet_result['latency_ms']:.2f} ms"
        )

    report_lines.append("")

    # DNS resolution
    report_lines.append("2. DNS RESOLUTION")

    dns_result = check_dns_resolution()
    dns_status = dns_result["successful"]

    if dns_status:
        print("DNS resolution: SUCCESSFUL")
        print(
            f"{dns_result['domain']} resolved to: "
            f"{dns_result['ip_address']}"
        )
    else:
        print(f"DNS resolution: FAILED for {dns_result['domain']}")

    report_lines.append(
        f"Status: {'SUCCESSFUL' if dns_status else 'FAILED'}" 
    )

    if dns_status:
        report_lines.append(
            f"{dns_result['domain']} resolved to: {dns_result['ip_address']}"
        )

    report_lines.append("")

    # Default gateway
    report_lines.append("3. DEFAULT GATEWAY")

    gateway_result = check_gateway_connection()
    gateway_status = gateway_result["available"]

    if gateway_result["found"]:
        print(f"Default gateway: {gateway_result['gateway']}")
    else:
        print("Default gateway: NOT FOUND")

    if gateway_status:
        print("Gateway connectivity: AVAILABLE")
    else:
        print("Gateway connectivity: UNAVAILABLE")

    if gateway_result["found"]:
        report_lines.append(f"Gateway: {gateway_result['gateway']}")
    else:
        report_lines.append("Gateway: NOT FOUND")

    report_lines.append(
        f"Status: {'AVAILABLE' if gateway_status else 'UNAVAILABLE'}"
    )

    report_lines.append("")

    # TCP port checks
    report_lines.append("4. TCP PORT CHECKS")

    port_results = []

    for port in [443, 80, 22]:
        tcp_result = check_tcp_port("google.com", port)

        port_results.append(tcp_result)

        print(
            f"TCP port {tcp_result['host']}:{tcp_result['port']} "
            f"- {tcp_result['status']}"
        )

        report_lines.append(
            f"Host: {tcp_result['host']}"
        )
        report_lines.append(
            f"Port: {tcp_result['port']}"
        )
        report_lines.append(
            f"Status: {tcp_result['status']}"
        )
        report_lines.append("")

    report_lines.append("")

    # Latency measurement
    report_lines.append("5. LATENCY MEASUREMENT")

    latency_results = measure_latency()

    print(f"\nLatency test for {latency_results['host']}")

    for index, latency in enumerate(latency_results["latencies"], start=1):
        latency_line = f"Attempt {index}: {latency:.2f} ms"

        print(latency_line)
        report_lines.append(latency_line)

    if latency_results["successful_packets"] > 0:
        print(
            f"Minimum latency: "
            f"{latency_results['min_latency']:.2f} ms"
        )
        print(
            f"Maximum latency: "
            f"{latency_results['max_latency']:.2f} ms"
        )
        print(
            f"Average latency: "
            f"{latency_results['average_latency']:.2f} ms"
        )
    else:
        print("No successful latency measurements.")

    print(
        f"Successful packets: "
        f"{latency_results['successful_packets']}/"
        f"{latency_results['successful_packets'] + latency_results['lost_packets']}"
    )

    print(f"Packet loss: {latency_results['packet_loss']:.1f}%")

    report_lines.append(f"Target: {latency_results['host']}")

    if latency_results["successful_packets"] > 0:
        report_lines.append(
            f"Minimum latency: {latency_results['min_latency']:.2f} ms"
        )
        report_lines.append(
            f"Maximum latency: {latency_results['max_latency']:.2f} ms"
        )
        report_lines.append(
            f"Average latency: {latency_results['average_latency']:.2f} ms"
        )
    else:
        report_lines.append("No successful latency measurements.")

    total_packets = (
        latency_results["successful_packets"]
        + latency_results["lost_packets"]
    )

    report_lines.append(
        f"Successful packets: "
        f"{latency_results['successful_packets']}/{total_packets}"
    )
    report_lines.append(
        f"Packet loss: {latency_results['packet_loss']:.1f}%"
    )

    report_lines.append("")
    report_lines.append("=" * 40)
    report_lines.append("END OF REPORT")

    report_content = "\n".join(report_lines)

    generate_report(report_content)


if __name__ == "__main__":
    run_diagnostics()

    
