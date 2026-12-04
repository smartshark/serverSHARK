"""Kerberos TGT renewer daemon for serverSHARK SLURM authentication.

Acquires and renews a Kerberos TGT in a shared credential cache using:
1. ``kinit -R`` (passwordless ticket renewal) while the ticket is valid and
   within its renewable window.
2. ``kinit -f`` reading the service account password from a mounted secret
   file via stdin only on startup or when renewal fails.

Stops immediately on authentication failures (bad password / locked account)
to prevent KDC/AD account lockouts.
"""

import logging
import os
import signal
import subprocess
import sys
import time

logging.basicConfig(
    level=os.environ.get("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s [%(levelname)s] kinit-renewer: %(message)s",
)
logger = logging.getLogger("kinit-renewer")

AUTH_FAILURE_MARKERS = (
    "Preauthentication failed",
    "Password incorrect",
    "Client's credentials have been revoked",
    "Client not found in Kerberos database",
    "Password has expired",
)

_running = True


def _handle_signal(signum, _frame):
    global _running
    logger.info("Received signal %d, shutting down.", signum)
    _running = False


def _run_cmd(cmd, input_bytes=None):
    return subprocess.run(
        cmd,
        input=input_bytes,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )


def has_valid_ticket():
    """Return True if the current credential cache has a valid TGT."""
    res = _run_cmd(["klist", "-s"])
    return res.returncode == 0


def try_renew():
    """Attempt passwordless renewal via ``kinit -R``. Return True on success."""
    if not has_valid_ticket():
        return False
    res = _run_cmd(["kinit", "-R"])
    if res.returncode == 0:
        logger.info("Renewed Kerberos TGT via kinit -R.")
        return True
    err = res.stderr.decode("utf-8", errors="replace").strip()
    logger.info("kinit -R failed (%s); falling back to password kinit.", err)
    return False


def kinit_with_password(principal, password_file, renewable_life):
    """Acquire a fresh forwardable/renewable TGT using the password file via stdin.

    Raises RuntimeError on fatal configuration or authentication errors.
    """
    if not os.path.isfile(password_file):
        raise RuntimeError(f"Password secret file not found: {password_file}")

    with open(password_file, "rb") as f:
        password_bytes = f.read().rstrip(b"\r\n")

    if not password_bytes:
        raise RuntimeError(f"Password secret file is empty: {password_file}")

    cmd = ["kinit", "-f"]
    if renewable_life:
        cmd.extend(["-r", renewable_life])
    cmd.append(principal)

    res = _run_cmd(cmd, input_bytes=password_bytes + b"\n")
    # Clear password bytes reference promptly
    del password_bytes

    if res.returncode == 0:
        logger.info("Acquired fresh Kerberos TGT for %s.", principal)
        return

    err = res.stderr.decode("utf-8", errors="replace").strip()
    if any(marker in err for marker in AUTH_FAILURE_MARKERS):
        raise RuntimeError(
            f"Fatal Kerberos authentication error for {principal}: {err}. "
            "Halting to avoid account lockout."
        )
    raise TransientKinitError(f"kinit failed for {principal}: {err}")


class TransientKinitError(Exception):
    """Temporary kinit failure (e.g., KDC unreachable) safe to retry with backoff."""


def main():
    signal.signal(signal.SIGTERM, _handle_signal)
    signal.signal(signal.SIGINT, _handle_signal)

    principal = os.environ.get("KRB5_PRINCIPAL", "").strip()
    if not principal:
        logger.error("KRB5_PRINCIPAL environment variable is required.")
        sys.exit(1)

    password_file = os.environ.get("KRB5_PASSWORD_FILE", "/run/secrets/krb5_password")
    renewable_life = os.environ.get("KRB5_RENEW_LIFE", "7d").strip()
    renew_interval = int(os.environ.get("KRB5_RENEW_INTERVAL", "3600"))
    retry_interval = int(os.environ.get("KRB5_RETRY_INTERVAL", "60"))

    ccname = os.environ.get("KRB5CCNAME", "")
    logger.info(
        "Starting for principal=%s, ccache=%s, interval=%ds",
        principal,
        ccname or "(default)",
        renew_interval,
    )

    while _running:
        sleep_seconds = renew_interval
        try:
            if not try_renew():
                kinit_with_password(principal, password_file, renewable_life)
        except TransientKinitError as exc:
            logger.warning("%s; retrying in %ds.", exc, retry_interval)
            sleep_seconds = retry_interval
        except RuntimeError as exc:
            logger.error("%s", exc)
            sys.exit(1)

        # Sleep in 1s increments so SIGTERM exits promptly
        for _ in range(sleep_seconds):
            if not _running:
                break
            time.sleep(1)


if __name__ == "__main__":
    main()
