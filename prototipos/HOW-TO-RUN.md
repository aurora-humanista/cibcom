# How to run the prototypes

*Versão em português: [COMO-RODAR.md](COMO-RODAR.md).*

This guide is for readers who want to reproduce the numbers of the six prototypes on their own
computer and have never used a terminal, or have nothing installed yet. It goes from installation to
results and says what should appear on the screen at each step. What each prototype computes and
what its results mean is in each prototype's guide (linked in the table); this page covers only how
to run them.

| Prototype | What it does | What it needs | How long |
|---|---|---|---|
| [closure-br](closure-br/GUIDE.md) | tests, with Brazil's 2015 data from IBGE, whether Cibcom's accounts add up | Python and numpy; internet to download less than 1 MB | seconds |
| [equilibrium-cost](equilibrium-cost/GUIDE.md) | simulates the rule that adjusts the cost of products when goods run short | Python and numpy | about three minutes |
| [plan-br](plan-br/GUIDE.md) | runs the production plan with 69 goods linked by a voucher budget, on the 2015 structure | Python and numpy; closure-br's data | about two minutes |
| [convergence-br](convergence-br/README.md) | tests production feedback under labour, input and capacity limits | Python, NumPy and SciPy. Includes a compact snapshot | seconds for one run, minutes for the grid |
| [investimentos](investimentos/README.md) | evaluates staged rail and drying investments and audits forecasts and deliveries | Python standard library, no data download | seconds |
| [labval-gpu](labval-gpu/GUIDE.md) | measures Paul Cockshott's program and redoes the computation on a graphics card | an NVIDIA card, Rust, Java, a lot of disk space | seconds for a short test, hours for everything |

The steps were tested on Windows 11, and the times were measured on a 12-core desktop computer; on a
laptop they can be a few times longer.

## 1. What to install first (once, for all of them)

### 1.1 Git and Git Bash

Git downloads the project's code. It comes with Git Bash, the window where you type the commands in
this guide.

1. Download the installer from <https://git-scm.com/download/win> and run it. The options already
   selected are fine: just click Next until the end.
2. Open Git Bash from the Start menu (type "Git Bash"). A window appears with a `$` and a blinking
   cursor. That is the terminal.

How to use the terminal:

- Type or paste a command and press Enter. To paste, right-click in the window and choose Paste, or
  press Shift+Insert.
- When a block has several commands, run them one at a time, in order. A command has finished when
  the `$` appears again on a new line; while it works, the window may sit still without showing
  anything.
- In this guide's command blocks, whatever follows a `#` is a comment. You can copy it along: the
  terminal ignores it.
- `~` is your user folder (`C:\Users\<your name>`). Git Bash opens there.
- `explorer .` opens the folder the terminal is in with Windows File Explorer (the dot means "here").
  It is the easiest way to find the results afterwards.

### 1.2 Python

1. Open <https://www.python.org/downloads/windows/>. The page lists Python's versions, newest first.
   Find the newest one that has a "Windows installer (64-bit)" link and download that file. (The
   page also offers the "Python install manager", another way to install; this guide describes only
   the "Windows installer".)
2. Run the downloaded file. **On the first screen, at the bottom, tick the box that mentions PATH**
   (in recent versions, "Add python.exe to PATH") before clicking "Install Now". That box starts
   unticked, and without it the terminal cannot find Python. (The PATH is the list of folders where
   the terminal looks for programs.)
3. When the installation finishes, close Git Bash and open it again. It only sees programs installed
   before it was opened.
4. Check:

   ```bash
   python --version
   ```

   It should print `Python 3.` and the rest of the version number. The prototypes were tested on
   versions 3.12, 3.13, 3.14 and 3.15. If something else appears, see
   [section 5](#5-when-something-goes-wrong).

### 1.3 numpy

numpy is a library for computing with tables of numbers, which the prototypes use. Install it with:

```bash
python -m pip install numpy
```

The last line should start with `Successfully installed numpy`, or with `Requirement already
satisfied` if it was already installed.

### 1.4 The code

```bash
cd ~                                                      # goes to your user folder
git clone https://github.com/aurora-humanista/cibcom.git  # downloads the project into the cibcom folder
```

Git prints a few progress lines and finishes without an error message. The project is in
`C:\Users\<your name>\cibcom`, and the prototypes in `cibcom/prototipos`. To download changes
published later, run `git pull` inside the `cibcom` folder.

## 2. closure-br

```bash
cd ~/cibcom/prototipos/closure-br            # goes into the prototype's folder
python scripts/fetch.py                      # downloads the IBGE data into the data/ folder
python -m unittest discover -s tests -t .    # runs the tests
python scripts/run.py                        # does the computation and writes the tables to results/
```

**`fetch.py`** downloads four files from IBGE's website, less than 1 MB in all, in a few seconds.
The data does not come with the code: it is downloaded straight from the source. It prints one line
per file, like this one:

```
mip2015_67.ods: 823,639 bytes from https://ftp.ibge.gov.br/Contas_Nacionais/...
```

If you run it again, it says `already present` for each file and does not download it again.

**The tests** take a few seconds, and the last line should be `OK`. If you run the tests before
downloading the data, you get `OK (skipped=` and a number: the tests that need the data are skipped.

**`run.py`** takes about a second and ends with a line that starts with `wrote` and lists the three
files it wrote, all in the `results` folder:

- `structure.md`: the structure of labour in Brazil in 2015;
- `closure.md`: the main tables and the scenarios (what they mean is in section 6 of the
  [guide](closure-br/GUIDE.md));
- `closure.csv`: every number, to open in a spreadsheet.

To see the files, run `explorer .` and open the `results` folder. The `.md` files are text: they
open in Notepad, and GitHub shows them formatted.

**To check that you reproduced the numbers**, run `git status`. If its answer ends with
`nothing to commit, working tree clean`, the tables you produced are identical to the repository's.
If it lists files in `results/` as `modified`, some number changed. That should only happen if IBGE
revised one of the four files after November 2026, when these steps were last tested.

## 3. equilibrium-cost

```bash
cd ~/cibcom/prototipos/equilibrium-cost      # goes into the prototype's folder
python -m unittest discover -s tests -t .    # runs the tests (about two minutes)
python scripts/run.py                        # runs the simulations (about a minute)
```

There is nothing to download here, and the output is always the same, down to the last digit.

**The tests** take longer than closure-br's because one of them runs every simulation. The last line
should be `OK`.

**`run.py`** ends with a line that starts with `wrote` and finishes with `and 6 charts`. It writes,
in the `results` folder:

- `summary.md`: the tables that the [guide](equilibrium-cost/GUIDE.md) and
  [RESULTS.md](equilibrium-cost/RESULTS.md) discuss;
- `runs.csv`: one row per simulation, to open in a spreadsheet;
- `proposed_sensitivity.csv`: sensitivity tests for the partial waiting list;
- `classes.csv`: the simulations of the product classes and of semi-annual replanning;
- `charts/`: the charts, each in a light and a dark version. To open one, drag the `.svg` file into
  a browser window.

To see the files, run `explorer .` and open the `results` folder.

**To check**, run `git status`, as for closure-br: `nothing to commit, working tree clean` means that
everything came out identical to the repository.

### 3.1 plan-br

plan-br uses closure-br's data and accounts to test two inventory policies from
equilibrium-cost. To test the project's production rule, see
[convergence-br](convergence-br/README.md). To run plan-br, first run closure-br's
`fetch.py` (section 2). Then run

```bash
cd ~/cibcom/prototipos/plan-br               # goes into the prototype's folder
python -m unittest discover -s tests -t .    # runs the tests (about half a minute)
python scripts/run.py                        # runs the 288 economies (about a minute)
```

**The tests** that need the data are skipped if it is not there; the last line should be `OK`.

**`run.py`** ends with a line that starts with `wrote` and says how many economies it ran. It writes, in
the `results` folder:

- `summary.md`: the tables that the [guide](plan-br/GUIDE.md) and [RESULTS.md](plan-br/RESULTS.md)
  discuss;
- `economies.csv`: one row per economy, to open in a spreadsheet;
- `goods_detail.csv`: the 69 goods, one per row, in four economies;
- `charts/`: the chart of d, in a light and a dark version.

**To check**, run `git status`, as for the others: `nothing to commit, working tree clean` means that
everything came out identical to the repository.

### 3.2 convergence-br

Open the local [painel.html](convergence-br/results/painel.html) in a browser to explore the
results in Portuguese. It works offline.

To reproduce a case in a Python 3.12 virtual environment, use Git Bash on Windows and run

```bash
cd ~/cibcom/prototipos/convergence-br
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python -m unittest discover -s tests -t .
.venv/Scripts/python scripts/run.py --suite custom --scenario combined --rule curves
```

On Linux or macOS replace `.venv/Scripts/python` with `.venv/bin/python`. The last command writes
the case to `scratch/custom/`. See the [README](convergence-br/README.md) for the full grid and
the dashboard. Only the tests that read IBGE's original spreadsheets require closure-br's data.

### 3.3 investimentos

Open the [railway panel](investimentos/results/painel.html) locally. It works offline. To repeat the simulation and the tests with Python 3.12, run the following commands.

```powershell
cd ~/cibcom/prototipos/investimentos
py -3.12 scripts/run.py
py -3.12 -m unittest discover -s tests -t .
```

The first Python command rebuilds the panel, summary and CSV files under `results/`. Add `--out scratch/reproduction` to write to another directory. See the [README](investimentos/README.md) for field definitions.

## 4. labval-gpu (optional and heavy)

This prototype is much more demanding than the preceding ones. It needs:

- an NVIDIA graphics card. The measurements in [RESULTS.md](labval-gpu/RESULTS.md) were made on an
  RTX 3080 with 10 GB. Step 1 of section 4.1 shows how to check yours;
- free disk space: about 12 GB for the full run, or 20 GB with the `large` option (section 4.4),
  because the larger test economies take a lot of room. The short test uses little. To see the free
  space, open "This PC" in File Explorer;
- 32 GB of RAM for the full run, because some Java checks ask for up to 24 GB. The short test runs
  with much less. To see how much your computer has, open Settings > System > About;
- internet for the first build, which downloads about 200 MB.

### 4.1 Installing

1. **The NVIDIA driver.** In Git Bash, run `nvidia-smi`. It should show a table with the card's name
   and the driver version. If it says `command not found`, install the latest driver from NVIDIA's
   website (<https://www.nvidia.com/Download/index.aspx>).
2. **Rust**, the language of the program that sends the work to the card. Download
   `rustup-init.exe` (64-bit) from <https://rustup.rs> and run it from Git Bash with these options,
   exactly as written:

   ```bash
   cd ~/Downloads
   ./rustup-init.exe -y --default-host x86_64-pc-windows-gnu --profile minimal
   ```

   The `x86_64-pc-windows-gnu` option avoids having to install Visual Studio. Check with
   `~/.cargo/bin/cargo --version`, which should answer `cargo 1.` and the rest of the version.
3. **Java**, version 17 or newer. It has to be the JDK (the development kit, which includes the
   `javac` compiler), not just the JRE. One free option is Eclipse Temurin, at
   <https://adoptium.net>. Close and reopen Git Bash, then check: `java -version` should show the
   version (17 or more), and `javac -version` should answer without `command not found`.
4. **Python and numpy** are already installed from section 1.

### 4.2 Building

```bash
cd ~/cibcom/prototipos/labval-gpu
bash scripts/build.sh
```

The first time, it downloads NVIDIA's compiler that prepares the code for the card (about 180 MB),
the Rust libraries and Cockshott's original program from GitHub, then builds everything. This takes
a few minutes, depending on the internet connection. The last line starts with `ok:`. Later runs
take seconds.

### 4.3 A short test

```bash
bash scripts/check.sh E5 512
```

It creates a test economy with 512 sectors, runs Cockshott's loop on it (in a Java copy) and the
version for the card, and compares the 11 passes one by one. It takes a few seconds. The last line
should look like this one:

```
E5 n=512 PASS (max=3.843e-15, limit=1e-11)
```

`PASS` means the two versions agree: the largest relative difference between them (`max`) is below
the limit (`limit`, here one part in a hundred billion). What each check verifies is in section 7
of the [guide](labval-gpu/GUIDE.md).

### 4.4 The full run

```bash
bash scripts/run-all.sh
```

It takes about an hour on the machine used for RESULTS.md, and longer on a slower one. Leave the Git Bash window open until the end and keep the computer from sleeping
(Settings > System > Power, or Power & battery): if the window is closed or the computer sleeps, the
run stops halfway.

It rebuilds, redoes the checks (in `results/checks.txt`), measures the times
(`results/measurements.txt`) and rewrites the tables (`results/tables.md`) and the charts. The few
checks it does not redo (some at 10 million sectors, and the all-cores one at 16,384) stay as they
were.

The last line first counts this run's checks: how many passed (`PASS`), how many failed (`FAIL`)
and how many printed nothing (`NOT-RUN`, for example because the economy the check uses could not
be generated). Those are the ones to look at. Next it counts the `earlier lines kept`, and how many
of them are a `FAIL` or `NOT-RUN` left from an earlier run: on the machine used for RESULTS.md, the
E4 lines for H at 10 million sectors are `NOT-RUN`, because Java ran out of memory solving H. Last, it
counts the old lines `dropped` because the script no longer runs their check, normally 0. Just above
the last line come the lines of `results/checks.txt` that are not `PASS`, and the dropped ones. Each
starts with the check and the size; a `NOT-RUN` line gives the command that shows why it printed
nothing, and what to do about a `FAIL (max=a-step-exited-with-` is in the table of section 5. If the
last line contains `tables.py failed` or `charts.py failed`, the tables or some charts are still
from an earlier run, and the message a little above says why.

On a computer other than the one used for RESULTS.md (Ryzen 9 5900X, 32 GB, RTX 3080), expect this:

- The checks should say `PASS`, with slightly different numbers in brackets. Two depend on the card.
  `memory` expects the card not to have room for an economy of 40,000 sectors, which needs about
  26 GB, so it fails on a card with more memory than that. `sparse-perf` requires at most
  5 milliseconds per pass and may fail on a slower card.
- The times will differ, so the tables and charts change. Each time measured again replaces the old
  one; only those at 10 million sectors remain the original machine's (with the `large` option,
  below, only the CPU ones). That is why the check of the documents' numbers, which runs at the end, will say
  `FAIL`: several lines appear saying which numbers changed, followed by a line that starts with
  `docs`. The documents quote the original machine's times, so this is expected.

`bash scripts/run-all.sh large` does all of this plus the checks and the GPU measurements with 10
million sectors. It takes a little longer and needs the 20 GB of disk.

To go back to the repository's results, run `git restore results`.

## 5. When something goes wrong

| What appears | What it means | What to do |
|---|---|---|
| `python: command not found`, or a message suggesting installing Python from the Microsoft Store | the terminal cannot find Python | uninstall Python (Settings > Apps > Installed apps), install it again ticking the PATH box (section 1.2), then close and reopen Git Bash. If the Store message persists, search Windows Settings for "app execution aliases" and turn off `python.exe` and `python3.exe` |
| `ModuleNotFoundError: No module named 'numpy'` | numpy is not installed for this Python | `python -m pip install numpy` |
| `can't open file` ... `No such file or directory` | the terminal is in the wrong folder | `cd ~/cibcom/prototipos/` followed by the prototype's name; `pwd` shows which folder you are in |
| closure-br's `run.py` answers with a line that starts with `missing` | the IBGE data has not been downloaded | `python scripts/fetch.py` |
| `fetch.py` ends with a connection error or with `bad download` | no internet, or IBGE's website is down | try again later; the files already downloaded are kept |
| the tests end with `FAILED` | the numbers were not reproduced: some result came out different from what was expected | the message above that line says which test failed and which number differed. Copy all of it and open an "issue" (a problem report) at <https://github.com/aurora-humanista/cibcom/issues>, pasting the message and saying which Python version you used |
| `nvidia-smi` or `javac`: `command not found` | the program is not installed (section 4.1), or Git Bash was opened before installing it | install it and reopen Git Bash |
| `~/.cargo/bin/cargo`: `No such file or directory` | Rust is not installed | run `rustup-init.exe` as in section 4.1 |
| a labval-gpu check answers `FAIL (max=a-step-exited-with-` and a number | one of the check's programs stopped with an error (for example, it did not find the card, or Windows stopped it for lack of memory) | run `nvidia-smi` to see whether the card answers; close other programs and run the check again (with less than 32 GB of memory, the largest sizes may never fit) |
| a labval-gpu line says `NOT-RUN (printed nothing` | the check printed no result, for example because the program that generates its economy stopped with an error | run the command the line gives, which shows the error |

## 6. Linux and macOS

closure-br and equilibrium-cost use only Python and should run the same way on Linux or macOS, in an
ordinary terminal (sometimes with `python3` instead of `python`), but this has not been tested.
labval-gpu runs only on Windows.
