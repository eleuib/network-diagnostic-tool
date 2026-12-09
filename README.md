# Network Diagnostic Tool

A Python-based network diagnostic tool developed on Ubuntu Linux to perform basic network connectivity checks, identify common connectivity issues, and generate diagnostic reports.

## Features

The tool performs the following network diagnostics:

- **Internet Connectivity:** Checks whether an external IP address is reachable and measures connection time.
- **DNS Resolution:** Verifies whether a domain name can be resolved to an IP address.
- **Default Gateway:** Identifies the default gateway and checks its availability using ICMP ping.
- **TCP Port Checking:** Tests whether a specified TCP port is open, closed, or times out.
- **Latency Measurement:** Measures network latency and calculates packet loss, minimum, maximum, and average latency.
- **Diagnostic Reports:** Generates timestamped text reports containing diagnostic results.

## Technologies Used

- Python 3
- Linux (Ubuntu)
- TCP/IP networking
- DNS
- ICMP and TCP
- Git
- Pytest

## Project Structure

```text
network-diagnostic-tool/
├── reports/
├── src/
│   └── main.py
├── tests/
│   └── test_main.py
├── requirements.txt
└── README.md
```

## Installation

Clone the repository:

```bash
git clone <repository-url>
cd network-diagnostic-tool
```

Create a Python virtual environment:

```bash
python3 -m venv .venv
```

Activate the virtual environment:

```bash
source .venv/bin/activate
```

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

## Usage

Run the diagnostic tool:

```bash
python src/main.py
```

The tool performs the configured network checks and displays the results in the terminal.

Diagnostic reports are automatically saved as timestamped text files in the `reports/` directory.

## Running Tests

Run the automated test suite with:

```bash
python -m pytest -v
```

The tests use mocking to simulate network responses and verify different diagnostic scenarios without relying on live network connectivity.

## Learning Objectives

This project was developed to strengthen practical skills in:

- Python programming and modular code organisation.
- Linux command-line operations.
- Network troubleshooting and diagnostics.
- TCP/IP, DNS, ICMP and TCP fundamentals.
- Error handling and input validation.
- Automated testing with Pytest.
- Technical documentation and Git version control.

## Future Improvements

Potential future enhancements include:

- More detailed network diagnostics.
- Improved command-line options.
- Additional diagnostic and reporting features.
- Enhanced input validation and error handling.

## Author

Personal learning project focused on Python development, Linux administration and practical network troubleshooting.
