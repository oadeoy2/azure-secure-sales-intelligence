"""Read-only proposed-egress guard; does not update a rule or prove static IP."""

import argparse
import ipaddress
import urllib.request


def check_egress(expected_cidr, observed_address):
    network = ipaddress.ip_network(expected_cidr, strict=True)
    observed = ipaddress.ip_address(observed_address.strip())
    if network.version != 4 or network.prefixlen != 32 or not network.network_address.is_global or network.network_address.is_multicast:
        raise ValueError("Require one explicitly reviewed public IPv4 /32.")
    if observed.version != 4 or not observed.is_global or observed.is_multicast or observed not in network:
        raise ValueError("Observed egress differs; stop without changing firewall rules.")
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-cidr", required=True)
    args = parser.parse_args()
    try:
        with urllib.request.urlopen("https://api.ipify.org", timeout=10) as response:
            observed = response.read(100).decode("ascii")
        check_egress(args.expected_cidr, observed)
    except Exception:
        print("EGRESS_CHECK_FAILED: stop; investigate privately, never auto-widen rules")
        return 1
    print("EGRESS_CHECK_PASS: current observation matches; stability/Azure path not proven")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
