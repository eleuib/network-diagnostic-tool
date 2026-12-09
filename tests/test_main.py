
import sys
from pathlib import Path
import socket
import builtins
import pytest

# Add the src directory to the Python import path
sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1] / "src")
)

import main


def test_check_dns_resolution_success(monkeypatch):
    """Test successful DNS resolution."""

    def mock_gethostbyname(domain):
        return "142.250.184.14"

    monkeypatch.setattr(
        main.socket,
        "gethostbyname",
        mock_gethostbyname
    )

    result = main.check_dns_resolution("google.com")

    assert result["successful"] is True
    assert result["domain"] == "google.com"
    assert result["ip_address"] == "142.250.184.14"


def test_check_dns_resolution_failure(monkeypatch):
    """Test failed DNS resolution."""

    def mock_gethostbyname(domain):
        raise socket.gaierror("DNS resolution failed")

    monkeypatch.setattr(
        main.socket,
        "gethostbyname",
        mock_gethostbyname
    )

    result = main.check_dns_resolution("invalid.example")

    assert result["successful"] is False
    assert result["domain"] == "invalid.example"
    assert result["ip_address"] is None
    

def test_check_internet_connection_success(monkeypatch):
    """Test successful internet connectivity."""

    class MockConnection:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

    def mock_create_connection(address, timeout):
        return MockConnection()

    monkeypatch.setattr(
        main.socket,
        "create_connection",
        mock_create_connection
    )

    result = main.check_internet_connection()

    assert result["available"] is True
    assert result["latency_ms"] is not None
    assert result["latency_ms"] >= 0


def test_check_internet_connection_success(monkeypatch):
    """Test successful internet connectivity."""

    class MockConnection:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

    def mock_create_connection(address, timeout):
        return MockConnection()

    monkeypatch.setattr(
        main.socket,
        "create_connection",
        mock_create_connection
    )

    result = main.check_internet_connection()

    assert result["available"] is True
    assert result["latency_ms"] is not None
    assert result["latency_ms"] >= 0

def test_check_internet_connection_failure(monkeypatch):
    """Test failed internet connectivity."""

    def mock_create_connection(address, timeout):
        raise OSError("Connection failed")

    monkeypatch.setattr(
        main.socket,
        "create_connection",
        mock_create_connection
    )

    result = main.check_internet_connection()

    assert result["available"] is False
    assert result["latency_ms"] is None


def test_check_gateway_connection_success(monkeypatch):
    """Test successful gateway connectivity."""

    monkeypatch.setattr(
        main,
        "get_default_gateway",
        lambda: "192.168.1.1"
    )

    class MockResult:
        returncode = 0

    monkeypatch.setattr(
        main.subprocess,
        "run",
        lambda *args, **kwargs: MockResult()
    )

    result = main.check_gateway_connection()

    assert result["found"] is True
    assert result["gateway"] == "192.168.1.1"
    assert result["available"] is True


def test_check_gateway_connection_not_found(monkeypatch):
    """Test gateway not found."""

    monkeypatch.setattr(
        main,
        "get_default_gateway",
        lambda: None
    )

    result = main.check_gateway_connection()

    assert result["found"] is False
    assert result["gateway"] is None
    assert result["available"] is False


def test_check_gateway_connection_unavailable(monkeypatch):
    """Test gateway found but not responding."""

    monkeypatch.setattr(
        main,
        "get_default_gateway",
        lambda: "192.168.1.1"
    )

    class MockResult:
        returncode = 1

    monkeypatch.setattr(
        main.subprocess,
        "run",
        lambda *args, **kwargs: MockResult()
    )

    result = main.check_gateway_connection()

    assert result["found"] is True
    assert result["gateway"] == "192.168.1.1"
    assert result["available"] is False


def test_check_tcp_port_open(monkeypatch):
    """Test TCP port open."""

    class MockConnection:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return False

    def mock_create_connection(address, timeout):
        return MockConnection()

    monkeypatch.setattr(
        main.socket,
        "create_connection",
        mock_create_connection
    )

    result = main.check_tcp_port("google.com", 443)

    assert result["host"] == "google.com"
    assert result["port"] == 443
    assert result["status"] == "OPEN"


def test_check_tcp_port_closed(monkeypatch):
    """Test TCP port closed."""

    def mock_create_connection(address, timeout):
        raise OSError("Connection refused")

    monkeypatch.setattr(
        main.socket,
        "create_connection",
        mock_create_connection
    )

    result = main.check_tcp_port("google.com", 22)

    assert result["host"] == "google.com"
    assert result["port"] == 22
    assert result["status"] == "CLOSED"


def test_check_tcp_port_timeout(monkeypatch):
    """Test TCP connection timeout."""

    def mock_create_connection(address, timeout):
        raise socket.timeout("Connection timed out")

    monkeypatch.setattr(
        main.socket,
        "create_connection",
        mock_create_connection
    )

    result = main.check_tcp_port("google.com", 443)

    assert result["host"] == "google.com"
    assert result["port"] == 443
    assert result["status"] == "TIMEOUT"


def test_measure_latency_success(monkeypatch):
    """Test successful latency measurements."""

    class MockResult:
        returncode = 0
        stdout = "64 bytes from 1.1.1.1: icmp_seq=1 ttl=57 time=15.5 ms"

    monkeypatch.setattr(
        main.subprocess,
        "run",
        lambda *args, **kwargs: MockResult()
    )

    result = main.measure_latency(host="1.1.1.1", count=3)

    assert result["host"] == "1.1.1.1"
    assert result["successful_packets"] == 3
    assert result["lost_packets"] == 0
    assert result["packet_loss"] == 0
    assert result["min_latency"] == 15.5
    assert result["max_latency"] == 15.5
    assert result["average_latency"] == 15.5


def test_measure_latency_packet_loss(monkeypatch):
    """Test partial packet loss."""

    class MockResult:
        def __init__(self, returncode, stdout):
            self.returncode = returncode
            self.stdout = stdout

    responses = [
        MockResult(
            0,
            "64 bytes from 1.1.1.1: icmp_seq=1 ttl=57 time=15.5 ms"
        ),
        MockResult(1, ""),
        MockResult(
            0,
            "64 bytes from 1.1.1.1: icmp_seq=3 ttl=57 time=20.5 ms"
        )
    ]

    def mock_run(*args, **kwargs):
        return responses.pop(0)

    monkeypatch.setattr(
        main.subprocess,
        "run",
        mock_run
    )

    result = main.measure_latency(host="1.1.1.1", count=3)

    assert result["successful_packets"] == 2
    assert result["lost_packets"] == 1
    assert abs(result["packet_loss"] - 33.3333333333) < 0.001
    assert result["min_latency"] == 15.5
    assert result["max_latency"] == 20.5
    assert result["average_latency"] == 18.0


def test_measure_latency_total_packet_loss(monkeypatch):
    """Test when all ping attempts fail."""

    class MockResult:
        returncode = 1
        stdout = ""

    monkeypatch.setattr(
        main.subprocess,
        "run",
        lambda *args, **kwargs: MockResult()
    )

    result = main.measure_latency(host="1.1.1.1", count=3)

    assert result["successful_packets"] == 0
    assert result["lost_packets"] == 3
    assert result["packet_loss"] == 100
    assert result["min_latency"] is None
    assert result["max_latency"] is None
    assert result["average_latency"] is None
    assert result["latencies"] == []

def test_generate_report_success(tmp_path, monkeypatch, capsys):
    """Test successful report generation."""

    project_directory = tmp_path / "project"
    fake_main_file = project_directory / "src" / "main.py"

    monkeypatch.setattr(
        main,
        "__file__",
        str(fake_main_file)
    )

    report_content = "Test report content"

    result = main.generate_report(report_content)

    assert result is not None

    report_path = Path(result)

    assert report_path.exists()
    assert report_path.read_text(encoding="utf-8") == report_content
    assert report_path.parent.name == "reports"
    assert report_path.name.startswith("diagnostic_report_")

    captured = capsys.readouterr()

    assert "Diagnostic report saved:" in captured.out

def test_generate_report_error(tmp_path, monkeypatch, capsys):
    """Test report generation when a file error occurs."""

    project_directory = tmp_path / "project"
    fake_main_file = project_directory / "src" / "main.py"

    monkeypatch.setattr(
        main,
        "__file__",
        str(fake_main_file)
    )

    def mock_open(*args, **kwargs):
        raise OSError("Permission denied")

    monkeypatch.setattr(
        builtins,
        "open",
        mock_open
    )

    result = main.generate_report("Test report content")

    assert result is None

    captured = capsys.readouterr()

    assert "Error saving diagnostic report:" in captured.out
    assert "Permission denied" in captured.out
    
def test_measure_latency_zero_count():
    """Test that zero count raises a ValueError."""

    with pytest.raises(ValueError, match="count must be a positive integer"):
        main.measure_latency(count=0)


def test_measure_latency_negative_count():
    """Test that negative count raises a ValueError."""

    with pytest.raises(ValueError, match="count must be a positive integer"):
        main.measure_latency(count=-1)


def test_measure_latency_float_count():
    """Test that float count raises a ValueError."""

    with pytest.raises(ValueError, match="count must be a positive integer"):
        main.measure_latency(count=2.5)


def test_measure_latency_boolean_count():
    """Test that boolean count raises a ValueError."""

    with pytest.raises(ValueError, match="count must be a positive integer"):
        main.measure_latency(count=True)
