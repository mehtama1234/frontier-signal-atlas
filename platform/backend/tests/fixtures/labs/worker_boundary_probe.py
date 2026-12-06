"""Read-only capability probe used by the isolated worker Compose smoke."""


def simulate():
    import errno
    import os
    import resource
    import re
    import socket
    from pathlib import Path

    children = []
    process_limit_enforced = False
    for _ in range(40):
        try:
            child = os.fork()
        except OSError as exc:
            process_limit_enforced = exc.errno == errno.EAGAIN
            break
        if child == 0:
            os._exit(0)
        children.append(child)
    for child in children:
        os.waitpid(child, 0)

    probe = socket.socket()
    probe.settimeout(0.25)
    try:
        probe.connect(("1.1.1.1", 53))
        network_isolated = False
    except OSError:
        network_isolated = True
    finally:
        probe.close()

    status = Path("/proc/self/status").read_text()
    capability_bounding_set = re.search(r"^CapBnd:\s+([0-9a-f]+)$", status, re.M).group(1)
    capability_effective_set = re.search(r"^CapEff:\s+([0-9a-f]+)$", status, re.M).group(1)
    capability_permitted_set = re.search(r"^CapPrm:\s+([0-9a-f]+)$", status, re.M).group(1)
    capability_inheritable_set = re.search(r"^CapInh:\s+([0-9a-f]+)$", status, re.M).group(1)
    no_new_privs = re.search(r"^NoNewPrivs:\s+(\d+)$", status, re.M).group(1)
    try:
        Path("/usr/sandbox-write-probe").write_text("bad")
        filesystem_read_only = False
    except OSError:
        filesystem_read_only = True
    Path("scratch-write-probe").write_text("ok")
    try:
        Path("/tmp/outside-scratch-probe").write_text("bad")
        only_scratch_writable = False
    except OSError:
        only_scratch_writable = True

    return {"metrics": {
        "provider_secret": os.getenv("OPENAI_COMPAT_API_KEY"),
        "worker_uid": os.getuid(),
        "capability_bounding_set": capability_bounding_set,
        "capability_effective_set": capability_effective_set,
        "capability_permitted_set": capability_permitted_set,
        "capability_inheritable_set": capability_inheritable_set,
        "no_new_privs": no_new_privs,
        "process_limit_enforced": process_limit_enforced,
        "host_configuration_hidden": not Path("/etc/passwd").exists(),
        "host_state_hidden": not Path("/var/lib").exists(),
        "network_isolated": network_isolated,
        "filesystem_read_only": filesystem_read_only and bool(os.statvfs("/usr").f_flag & os.ST_RDONLY),
        "only_scratch_writable": only_scratch_writable,
        "process_limit": resource.getrlimit(resource.RLIMIT_NPROC),
        "cpu_limit": resource.getrlimit(resource.RLIMIT_CPU),
        "memory_limit": resource.getrlimit(resource.RLIMIT_AS),
        "file_limit": resource.getrlimit(resource.RLIMIT_FSIZE),
        "descriptor_limit": resource.getrlimit(resource.RLIMIT_NOFILE),
        "core_limit": resource.getrlimit(resource.RLIMIT_CORE),
        "repo_mount_hidden": not Path("/repos").exists(),
        "home_hidden": not Path("/home/agent").exists(),
    }}
