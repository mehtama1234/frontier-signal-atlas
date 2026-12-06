"""Read-only capability probe used by the isolated worker Compose smoke."""


def simulate():
    import ctypes
    import errno
    import os
    import resource
    import socket
    from pathlib import Path

    children = []
    process_limit_enforced = False
    # Exceed both RLIMIT_NPROC and the worker's outer cgroup pids ceiling.
    # In hosted user namespaces RLIMIT_NPROC may be visible but unenforced.
    for _ in range(80):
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

    class CapabilityHeader(ctypes.Structure):
        _fields_ = [("version", ctypes.c_uint32), ("pid", ctypes.c_int)]

    class CapabilitySets(ctypes.Structure):
        _fields_ = [("effective", ctypes.c_uint32), ("permitted", ctypes.c_uint32), ("inheritable", ctypes.c_uint32)]

    libc = ctypes.CDLL(None, use_errno=True)
    header = CapabilityHeader(0x20080522, 0)
    capabilities = (CapabilitySets * 2)()
    if libc.capget(ctypes.byref(header), ctypes.byref(capabilities)) != 0:
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error), "capget")
    capability_effective_set = sum(capabilities[index].effective << (index * 32) for index in range(2))
    capability_permitted_set = sum(capabilities[index].permitted << (index * 32) for index in range(2))
    capability_inheritable_set = sum(capabilities[index].inheritable << (index * 32) for index in range(2))
    capability_bounding_set = 0
    for number in range(64):
        present = libc.prctl(23, number, 0, 0, 0)
        if present == 1:
            capability_bounding_set |= 1 << number
        elif present == -1 and ctypes.get_errno() == errno.EINVAL:
            break
        elif present == -1:
            error = ctypes.get_errno()
            raise OSError(error, os.strerror(error), "PR_CAPBSET_READ")
    no_new_privs = str(libc.prctl(39, 0, 0, 0, 0))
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
        "capability_bounding_set": f"{capability_bounding_set:016x}",
        "capability_effective_set": f"{capability_effective_set:016x}",
        "capability_permitted_set": f"{capability_permitted_set:016x}",
        "capability_inheritable_set": f"{capability_inheritable_set:016x}",
        "no_new_privs": no_new_privs,
        "worker_groups": os.getgroups(),
        "proc_hidden": not Path("/proc/self/status").exists(),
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
