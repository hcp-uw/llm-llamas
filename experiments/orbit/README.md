# Optional ORBIT environment

ORBIT runs in an independent Python environment. Use the upstream release wheel and let its declared dependencies select the compatible Inspect AI revision. ORBIT 2.2.0 pins Inspect AI at commit `c574b6bf`. Git and network access are needed for dependency installation. [ORBIT installation and compatibility notes](https://github.com/wlanderson0/orbit#installation-and-first-run)

Download the wheel for your chosen version from the [ORBIT releases](https://github.com/wlanderson0/orbit/releases). From this directory, create an environment and install the downloaded wheel. Replace the example path with the wheel's actual path.

Windows PowerShell

```powershell
uv venv --python 3.11 .venv
uv pip install --python .venv/Scripts/python.exe "C:/path/to/downloaded-orbit.whl"
```

macOS

```sh
uv venv --python 3.11 .venv
uv pip install --python .venv/bin/python "/path/to/downloaded-orbit.whl"
```

Use the upstream offline two-agent example to generate a sample log. Keep raw logs local and commit only sanitized fixtures for adapter tests.
