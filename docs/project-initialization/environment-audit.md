# ZhiYan Environment Audit

Audit date: 2026-12-02, Asia/Shanghai.

## Project Directory

| Item | Result |
| --- | --- |
| Working directory | `D:\Objects\ZhiYan` |
| Initial contents | Empty |
| Git repository | Not initialized at audit time |
| Existing user files | None found |
| Action taken before audit | Read-only inspection only |

## Host Environment

| Item | Result |
| --- | --- |
| OS | Windows 10 Pro 26H2 |
| OS build | 10.0.26300.9974 |
| Architecture | 64-bit x64 |
| Logical processors | 20 |
| Shell | PowerShell 7.6.9 |
| WSL | Not available; the WSL launcher exits with an installation message |
| D: free space | Approximately 1.12 GB at audit time |
| C: free space | Approximately 65.47 GB at audit time |

The D: drive is the writable project volume but has limited free space. The
initial dependency strategy must therefore stay small and avoid container
images, large model files, and duplicated package stores.

## Development Tools

| Tool | Result |
| --- | --- |
| Git | 2.56.1.windows.1 |
| Python in PATH | Not available |
| `py` launcher | Present, but its default Python 3.14 installation was not usable |
| Project Python | `D:\Environments\Anaconda\envs\ZhiYan\python.exe`, Python 3.11.0 |
| pip in project environment | 26.2.2 |
| Node.js | v24.15.0 |
| npm | 11.12.1 |
| pnpm | Present in bundled runtime, but blocked by sandbox access to the user profile |
| Docker CLI | 29.10.1 |
| Docker Compose | 5.8.1 |
| uv | Not found |
| make | Not found |
| pytest | Not installed in the project environment |
| Ruff | Not installed in the project environment |
| mypy | Not installed in the project environment |
| GitHub CLI | Not found |

Docker configuration under the user profile was not readable in the sandbox.
Docker daemon availability was therefore not verified.

## Available Python Packages

Relevant packages already installed in the specified environment:

| Package | Version |
| --- | --- |
| fastapi | 0.165.0 |
| uvicorn | 0.55.0 |
| pydantic | 2.14.4 |
| pydantic-settings | 2.16.3 |
| httpx | 0.29.0 |
| SQLAlchemy | 2.1.9 |
| PyYAML | 6.0.4 |

The environment contains additional AI, data, and UI packages, but they are
not evidence that ZhiYan needs them. They are not selected for Phase 1.

## Environment Constraints

1. Network access is disabled by default in the execution sandbox.
2. The D: volume has limited free space.
3. The global `python` command is unavailable; explicit interpreter paths are
   required.
4. Python 3.11.0 is an early patch release. The latest available 3.11 patch
   should be used for development and CI when the environment is refreshed.
5. Installing development dependencies into the supplied environment would
   modify a shared environment and is not the default project workflow.
6. The audited reference directory is not a Git repository, so remote history
   and ownership cannot be established from local metadata.

## Recommended Local Development

Use a project-local virtual environment based on the supplied Python:

```powershell
& 'D:\Environments\Anaconda\envs\ZhiYan\python.exe' -m venv .venv --system-site-packages
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

The `--system-site-packages` option reduces duplicate disk use for runtime
packages already present. CI installs from `pyproject.toml` without relying on
the host environment.

## Audit Conclusion

The directory was safe to initialize. The host supports a small Python API
service and Node.js tooling, but it does not justify a multi-service or
container-first architecture. Phase 1 should use one Python application, a
local virtual environment, and lightweight quality tooling.
