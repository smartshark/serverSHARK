import shlex
import subprocess


class ShellHandler:
    """Execute remote commands and file transfers via OpenSSH (supporting Kerberos/GSSAPI)."""

    def __init__(
        self,
        host,
        user,
        psw,
        port,
        tunnel_host,
        tunnel_user,
        tunnel_psw,
        tunnel_port,
        use_tunnel,
        bind_port=10020,
        key_path=None,
    ):
        self.host = host
        self.user = user
        self.port = port
        self.tunnel_host = tunnel_host
        self.tunnel_user = tunnel_user
        self.tunnel_port = tunnel_port
        self.use_tunnel = use_tunnel
        self.key_path = key_path

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        return

    def _target(self):
        return f"{self.user}@{self.host}" if self.user else self.host

    def _base_opts(self, port_flag):
        opts = [
            port_flag,
            str(self.port),
            "-o",
            "BatchMode=yes",
            "-o",
            "GSSAPIAuthentication=yes",
            "-o",
            "GSSAPIDelegateCredentials=yes",
            "-o",
            "StrictHostKeyChecking=accept-new",
        ]
        if self.key_path:
            opts.extend(["-i", self.key_path])
        if self.use_tunnel and self.tunnel_host:
            jump = f"{self.tunnel_user}@{self.tunnel_host}" if self.tunnel_user else self.tunnel_host
            if self.tunnel_port:
                jump = f"{jump}:{self.tunnel_port}"
            opts.extend(["-J", jump])
        return opts

    def _ensure_kerberos_ticket(self):
        if self.key_path:
            return
        res = subprocess.run(
            ["klist", "-s"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        if res.returncode != 0:
            raise RuntimeError(
                "No valid Kerberos ticket found (klist -s failed). "
                "Ensure kinit-renewer is running or run 'kinit -f <principal>'."
            )

    def execute(self, cmd, check=False):
        self._ensure_kerberos_ticket()
        proc = subprocess.run(
            ["ssh", *self._base_opts("-p"), self._target(), cmd],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
        )
        if check and proc.returncode != 0:
            raise RuntimeError(f"Command failed (exit {proc.returncode}): {cmd}\n{proc.stderr.strip()}")
        return proc.stdout.splitlines(keepends=True), proc.stderr.splitlines(keepends=True)

    def execute_file(self, cmd, order_needed=False):
        stdout, stderr = self.execute(cmd)
        if order_needed:
            return stdout
        return stdout, stderr

    def put_file(self, local_path, remote_path):
        self._ensure_kerberos_ticket()
        subprocess.run(
            ["scp", *self._base_opts("-P"), local_path, f"{self._target()}:{remote_path}"],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
        )

    def read_file(self, remote_path):
        self._ensure_kerberos_ticket()
        proc = subprocess.run(
            ["ssh", *self._base_opts("-p"), self._target(), f"cat {shlex.quote(remote_path)}"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
        )
        if proc.returncode != 0:
            if "No such file or directory" in proc.stderr:
                raise FileNotFoundError(remote_path)
            raise RuntimeError(f"Failed to read {remote_path}: {proc.stderr.strip()}")
        return proc.stdout.splitlines(keepends=True)
