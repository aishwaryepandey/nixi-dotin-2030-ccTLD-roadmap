"""Optional live DNS probe (needs internet and the 'dnspython' package).

Checks for a DS record at the parent zone, i.e. whether a domain has a signed
delegation. Failures are reported per domain; the function never raises.
"""
from __future__ import annotations

import pandas as pd

try:  # optional dependency
    import dns.resolver
    import dns.exception
    _HAVE_DNS = True
except ImportError:  # pragma: no cover
    _HAVE_DNS = False


def check_ds(domain: str, timeout: float = 4.0) -> tuple[bool | None, str]:
    """Return (ds_present, detail). ds_present is None when the check could not run."""
    if not _HAVE_DNS:
        return None, "dnspython not installed"
    resolver = dns.resolver.Resolver()
    resolver.lifetime = timeout
    try:
        resolver.resolve(domain, "DS")
        return True, "DS record found"
    except dns.resolver.NoAnswer:
        return False, "no DS record"
    except dns.resolver.NXDOMAIN:
        return None, "domain does not exist"
    except (dns.exception.Timeout, dns.resolver.NoNameservers, OSError) as exc:
        return None, f"lookup failed: {type(exc).__name__}"


def probe_domains(domains: list[str]) -> pd.DataFrame:
    rows = []
    for d in domains:
        present, detail = check_ds(d)
        rows.append({"domain": d, "ds_present": present, "detail": detail})
    return pd.DataFrame(rows)
