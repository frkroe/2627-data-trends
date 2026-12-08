# Setup guide

The setup has **two parts**. Do part A now; part B comes after Day 2.

| Part | When | What | Time |
|---|---|---|---|
| **A** | **Before 16 December 2026** | Google Colab: everything for Days 1 and 2 | 10 minutes |
| **B** | **Christmas break, before 4 January 2027** | Docker, Git, VS Code, Ollama and a free Gemini key for Days 3 and 4 (15 GB free disk space) | 45–60 minutes, mostly waiting for downloads |

Don't worry if you have never used Docker: on Day 2 we explain what it is and why we need it, and we show the commands in class. Then you install it at home.

---

# Part A · Before the first class (10 minutes)

On Days 1 and 2 **everything runs in Google Colab**, in your browser. You install nothing on your laptop.

## A1 · Google account

You need a Google account (a normal Gmail account works) to use Google Colab.

## A2 · Test Google Colab

1. Open this notebook in Colab: [setup/colab_check.ipynb](https://colab.research.google.com/github/frkroe/2627-data-trends/blob/main/setup/colab_check.ipynb)
2. Click **Runtime → Run all**. Colab warns that the notebook was not written by Google: click **"Run anyway"**.
3. Wait about 2 minutes. The last cell must print **🎉 Colab is ready!**
4. **Take a screenshot** of the last cell and **send it to the teacher.**

That's all for Days 1 and 2. ✅

## How we open the exercises in class

You'll do this at the start of each notebook:

1. Open the course page: **https://github.com/frkroe/2627-data-trends** and go to the folder of the day (e.g. `day_1_ingestion_spark`).
2. In the table, click the **Open in Colab** badge next to the notebook.
3. Colab warns *"This notebook was not authored by Google"*: click **Run anyway**.
4. **File → Save a copy in Drive**, so your answers are kept.
5. Run the first cell (**Setup**). It downloads the course data and installs the tools (about 1 minute).

You don't need to download zip files, upload anything or install Git. Every notebook brings its own data.

> 💡 Each notebook runs on its own Colab machine, and files you create there disappear when the session ends. That's no problem: every notebook automatically uses the ready-made results in `checkpoints/` when it can't find yours.

---

# Part B · During the Christmas break (before 4 January 2027)

Days 3 and 4 run **on your laptop**, in Docker. The downloads are big (about 4 GB), so do this **at home, with good wifi**, not on the university wifi.

| Tool | Why |
|---|---|
| **Docker Desktop** | Runs Mage, Qdrant and n8n on your laptop |
| **Git** | Downloads the course repository |
| **VS Code** | Editing files (dbt models, scripts) |
| **Ollama** + a free **Gemini API key** | The AI part of Day 4: embeddings on your laptop, answers from Google's free tier |

**Minimum laptop:** 8 GB RAM, **15 GB free disk space** (the images take about 9 GB once unpacked).
No laptop that can run Docker? No problem: tell the teacher, and you'll pair with a classmate on Days 3 and 4.

## B1 · Install Git and VS Code

1. **Git:** https://git-scm.com/downloads (Windows: keep all default options).
2. **VS Code:** https://code.visualstudio.com/
3. In VS Code, open the Extensions panel (`Ctrl+Shift+X` / `Cmd+Shift+X`) and install:
   - **Python** (Microsoft)
   - **Jupyter** (Microsoft)
   - **Container Tools** / **Docker** (Microsoft)

## B2 · Install Docker Desktop

### Windows
1. Open **PowerShell as administrator** and run:
   ```powershell
   wsl --install
   ```
   Restart your laptop when it asks you to.
2. Download and install **Docker Desktop**: https://docs.docker.com/desktop/setup/install/windows-install/
   Keep the option **"Use WSL 2 instead of Hyper-V"** selected.
3. Start Docker Desktop and wait until the bottom-left corner says **"Engine running"**.

> If Docker says *"Virtualization must be enabled"*, see [Troubleshooting](#troubleshooting).

### macOS
1. Download **Docker Desktop**. Choose **Apple Silicon** (M1/M2/M3/M4) or **Intel**. To check which one you have: Apple menu → About This Mac.
   https://docs.docker.com/desktop/setup/install/mac-install/
2. Start Docker Desktop and wait until it says **"Engine running"**.

### Linux
Install Docker Engine and the Compose plugin: https://docs.docker.com/engine/install/

### Give Docker enough memory
Docker Desktop → **Settings → Resources**: at least **4 GB memory**.
(Windows with WSL 2: see [Troubleshooting](#troubleshooting) if the check shows less than 4 GB.)

## B3 · Get the course repository and download the images

Open a terminal (Windows: PowerShell; macOS: Terminal) and run:

```bash
git clone https://github.com/frkroe/2627-data-trends.git
cd 2627-data-trends
docker compose --profile all pull
```

The last command downloads about **2–3 GB** (about 9 GB on disk once unpacked). On a slow connection it can take 20–40 minutes, so let it run.
Already cloned the repository? Then run `git pull` inside the folder instead of `git clone`.

## B4 · Ollama and a free Gemini API key (for Day 4)

There is **no paid API key** in this course. On Day 4 the embeddings run on your laptop with **Ollama**, and the chatbot answers with Google **Gemini** on its free tier.

**1. Install Ollama**

| System | How |
|---|---|
| macOS | Download the app from https://ollama.com/download and open it (it lives in the menu bar). |
| Windows | Download the installer from https://ollama.com/download and run it (it lives in the system tray). Use the commands below in **PowerShell**. |
| Linux | `curl -fsSL https://ollama.com/install.sh \| sh` |

**2. Linux only: let Docker reach Ollama.** On Linux, Ollama only listens on `127.0.0.1`, so the n8n container cannot reach it. Make it listen on all interfaces:

```bash
sudo systemctl edit ollama
# add these two lines in the editor, save and close:
#   [Service]
#   Environment="OLLAMA_HOST=0.0.0.0"
sudo systemctl restart ollama
```

(macOS and Windows with Docker Desktop need nothing here.)

**3. Download the embedding model** (~1.2 GB):

```bash
ollama pull bge-m3
ollama list          # bge-m3:latest must appear
```

`bge-m3` turns text into vectors and understands Spanish, English and German. Optional, for the 🚀 fully local chatbot: `ollama pull qwen2.5:1.5b` (~1 GB more).

**4. Create your Gemini API key** (free, no credit card, 2 minutes):

1. Open https://aistudio.google.com/apikey and sign in with a Google account (a personal one; university accounts sometimes have AI Studio switched off).
2. Accept the terms → **Create API key**. Copy the key (it starts with `AIza…`) and keep it in a password manager or a private note.
3. **Never** put the key in Git, a notebook, a screenshot or a chat. It is personal, like a password.

The free tier has limits (requests per minute and per day). That is plenty for the course, as long as we only use Gemini for the **answers**, not for the embeddings.

## B5 · Run the setup check and send the screenshot

From the repository folder:

| System | Command |
|---|---|
| macOS / Linux | `bash setup/check_setup.sh` |
| Windows | `powershell -ExecutionPolicy Bypass -File setup\check_setup.ps1` |

✅ Everything green? **Take a screenshot** and **send it to the teacher before 4 January.**
❌ Something red? Check [Troubleshooting](#troubleshooting). Still stuck? Send the screenshot anyway, before 6 January, so we can fix it **before** Day 3.

## B6 · Before Days 3 and 4

```bash
cd 2627-data-trends
git pull
```

This gets the latest exercises.

---

## Troubleshooting

<details>
<summary><b>Windows: "Virtualization must be enabled" / WSL does not start</b></summary>

Virtualization must be switched on in the BIOS/UEFI of your laptop.
1. Restart the laptop and open the BIOS. The key is usually `F2`, `F10`, `Del` or `Esc` right after switching on; search the web for "*your laptop model* enter BIOS".
2. Look for **Intel VT-x**, **Intel Virtualization Technology**, **AMD-V** or **SVM Mode** and set it to **Enabled**.
3. Save and restart, then run `wsl --install` again in an administrator PowerShell.
</details>

<details>
<summary><b>Windows: Docker shows less than 4 GB of memory</b></summary>

With WSL 2, the memory is configured in a file. Create or edit `C:\Users\<your-user>\.wslconfig`:
```ini
[wsl2]
memory=4GB
```
Then run `wsl --shutdown` in PowerShell and start Docker Desktop again.
</details>

<details>
<summary><b>"docker: command not found" or "Cannot connect to the Docker daemon"</b></summary>

Docker Desktop is not running. Start it and wait until it says **"Engine running"**, then try again.
</details>

<details>
<summary><b>"port is already allocated"</b></summary>

Another program uses the same port (often a local PostgreSQL on 5432 or another web server on 8080). Stop that program, or stop old containers with:
```bash
docker ps            # see what is running
docker stop <name>
```
</details>

<details>
<summary><b>The download (docker pull) stops or is very slow</b></summary>

Run the same command again: it continues where it stopped. If it really does not work, tell the teacher. A USB stick with all the images will be available in class.
</details>

<details>
<summary><b>My laptop is very slow when Docker runs</b></summary>

- Only start the services of the current day (for example `docker compose --profile dia4 up -d`), never `--profile all up`.
- Close other heavy programs (browser tabs, Teams, games).
- Stop everything after class: `docker compose --profile all down`.
</details>

<details>
<summary><b>Ollama: the download (ollama pull) fails</b></summary>

Run the same command again: it continues where it stopped. Some company or university networks block the Ollama download servers (an error about a certificate or `x509`): try at home or with your phone's hotspot.
</details>

<details>
<summary><b>Windows: the PowerShell script does not run ("running scripts is disabled")</b></summary>

Use exactly this command, which allows the script only for this one run:
```powershell
powershell -ExecutionPolicy Bypass -File setup\check_setup.ps1
```
</details>
