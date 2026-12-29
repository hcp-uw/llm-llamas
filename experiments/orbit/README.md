# Optional ORBIT environment

ORBIT runs in an independent Python environment. Use the upstream release wheel and let its declared dependencies select the compatible Inspect AI revision. ORBIT 2.2.0 pins Inspect AI at commit `c574b6bf`. Git and network access are needed for dependency installation. [ORBIT installation and compatibility notes](https://github.com/wlanderson0/orbit#installation-and-first-run)

Download the wheel for your chosen version from the [ORBIT releases](https://github.com/wlanderson0/orbit/releases). From this directory, create an environment and install the downloaded wheel. Replace the example path with the wheel's actual path.


Loading older messages…
whihc read me (s) and i modiftying...??
Just one README:

llm-llamas-team/
├── README.md                  ← Leave unchanged
├── backend/
├── docs/
├── frontend/
└── experiments/
    └── orbit/
        ├── README.md          ← Modify this one
        ├── overrides.txt
        └── export_events.py
From your current backend/ terminal, open it with:

code ../experiments/orbit/README.md

Make the installation command changes and append the new sections from my previous message.

That's it. The root README and docs/integrations.md can remain unchanged for now.


1 selection
1. Update the existing installation commands Add --override overrides.txt to bo…
what in the world does this mean?
Remember when we tried installing ORBIT and got this error?

Requirements contain conflicting URLs for package `inspect-ai`
That happened because ORBIT depends on two other Python libraries:

ORBIT 2.2.0
Inspect AI

Specific Git commit

c574b6bf

Inspect Swarm

Also requires Inspect AI, but specifies the main branch instead.

Conflicting dependency requirements

uv doesn't know which revision to install.

We fixed this earlier by creating overrides.txt, which explicitly tells uv which version of Inspect AI to use.

Then we successfully installed ORBIT.

Why change the README?
Because if another teammate follows the original installation instructions, they may encounter the exact same error we did.

Adding:

--override overrides.txt

tells uv to use our dependency fix when installing ORBIT.

We're just documenting the solution we already found so that everyone else can install it successfully too.

If you want a simpler explanation in the README, I'd write:

ORBIT installation may fail because ORBIT and Inspect Swarm require different revisions of Inspect AI. Use the included overrides.txt file to resolve this dependency conflict.

That's all it means. We're not introducing a new dependency or changing ORBIT itself.

yea ok but where do i writ ehtis im really ocnfused i want to incide this esnetence and uhhh haha can u tell me wher eot writ ewhat
Okay! Open experiments/orbit/README.md.

Find the section that currently looks like this:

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
Replace just that section with this:

ORBIT installation may fail because ORBIT and Inspect Swarm require different revisions of Inspect AI. Use the included `overrides.txt` file to resolve this dependency conflict.

Windows PowerShell

```powershell
uv venv --python 3.11 .venv
uv pip install --python .venv/Scripts/python.exe "C:/path/to/downloaded-orbit.whl"
```

macOS

```sh
uv venv --python 3.11 .venv
uv pip install --python .venv/bin/python  --override overrides.txt "/path/to/downloaded-orbit.whl"
```

Use the upstream offline two-agent example to generate a sample log. Keep raw logs local and commit only sanitized fixtures for adapter tests.


## Run the benchmark and export events

Download the ORBIT 2.2.0 source archive from the release page and extract `examples/first_benchmark.py` into this directory.

Run the offline two-agent benchmark:

Windows PowerShell:

```powershell
.\.venv\Scripts\python.exe first_benchmark.py --log-dir logs/first-benchmark
```

macOS:

```sh
.venv/bin/python first_benchmark.py --log-dir logs/first-benchmark
```

To convert the generated Inspect AI logs into AgentEvent records, run:

Windows PowerShell:

```powershell
$env:PYTHONPATH = (Resolve-Path ../../backend).Path
$log = Get-ChildItem logs/first-benchmark/*.eval | Select-Object -First 1
.\.venv\Scripts\python.exe export_events.py $log.FullName
```

macOS:

```sh
export PYTHONPATH="$(cd ../../backend && pwd)"
.venv/bin/python export_events.py "$(ls -t logs/first-benchmark/*.eval | head -n 1)"
```

The adapter matches send and delivery records and saves the converted events to `logs/agent_events.json`. Each sample-epoch is treated as a separate session.

## Visualize ORBIT events

From the backend directory, set `ORBIT_EVENTS_FILE` before starting the backend.

Windows PowerShell:

```powershell
$env:ORBIT_EVENTS_FILE = (Resolve-Path ../experiments/orbit/logs/agent_events.json).Path
```

macOS:

```sh
export ORBIT_EVENTS_FILE="$(pwd)/../experiments/orbit/logs/agent_events.json"
```

Start the backend and frontend as described in the root README.

The dashboard displays the first exported session. If the environment variable is not set, the original sample data is used.

The current adapter processes saved logs, supports single-record deliveries, and does not retain message content. The sample trace manually flags an interaction for demonstration rather than detecting malicious content.

