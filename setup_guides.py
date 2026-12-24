"""Installation guides, shown in the course list just before the lecture that needs the software."""
import html, re

# id, before lecture, short name, title, facts, why, blocks
# block: (heading, text or None, {os: [(note, code)]} or [(note, code)])
ALL = ("win", "mac", "linux")
OS = {"win": "Windows", "mac": "macOS", "linux": "Linux (Ubuntu)"}
APT = [("Git, Java 17 and curl:", "sudo apt update\nsudo apt install -y git curl openjdk-17-jdk"),
       ("uv, a small tool that installs the right Python for you:", "curl -LsSf https://astral.sh/uv/install.sh | sh"),
       ("Close this window and open a new one, so that `uv` is found.", None)]
GUIDES = [
dict(id="spark", lec=1, name="Python, Java, Git and PySpark", title="Set up your laptop for Spark",
 facts=[("Time", "30 to 45 minutes"), ("Free disk", "4 GB, plus Ubuntu on Windows"), ("Memory", "8 GB or more"), ("Cost", "free")],
 used="Lectures 1 to 11, and again for tests in Lecture 29",
 why="Spark runs on Java, and we drive it from Python. Every student should have the same versions: **Python 3.11, Java 17 and Spark 3.5.1**.",
 steps=[
 ("Install the base tools", None, {
  "win": [("Spark and Airflow work best on Linux. Windows can run Ubuntu inside it (WSL). Open **PowerShell as administrator** and run:", "wsl --install"),
          ("Restart the laptop, open **Ubuntu** from the Start menu, and choose a user name and password. You will not see the password while you type it. From now on, work in this Ubuntu window.", None)] + APT,
  "mac": [("If `brew --version` fails, first install Homebrew from [brew.sh](https://brew.sh). Then:", "brew install git uv openjdk@17"),
          ("Tell the terminal where Java is:", "echo 'export JAVA_HOME=\"$(brew --prefix openjdk@17)\"' >> ~/.zshrc\necho 'export PATH=\"$JAVA_HOME/bin:$PATH\"' >> ~/.zshrc\nsource ~/.zshrc")],
  "linux": APT}),
 ("Tell Git who you are", "Use the name and email of your GitHub account. This is needed once.", [(None, 'git config --global user.name "Your Name"\ngit config --global user.email "you@example.com"')]),
 ("Make the course folder and its Python environment", "Your instructor shares the starter files on the LMS. Put them in this folder.", [
  (None, "mkdir -p ~/etl-course && cd ~/etl-course\nuv venv --python 3.11 --seed .venv\nsource .venv/bin/activate"),
  ("Your prompt now starts with `(.venv)` or `(etl-course)`. Install Spark and Jupyter:", "pip install pyspark==3.5.1 pandas pyarrow notebook")]),
 ("Install an editor", "Download [VS Code](https://code.visualstudio.com/download) and add the Python extension. On Windows also add the **WSL** extension, then type `code .` in the Ubuntu window.", []),
 ("Check that it works", "The last command starts Spark, counts 1,000 rows and stops.", [
  (None, "python --version\njava -version\npyspark --version\npython -c \"from pyspark.sql import SparkSession; print('rows:', SparkSession.builder.getOrCreate().range(1000).count())\"")]),
 ("Start Jupyter when a lab uses a notebook", "A browser tab opens. Press `Ctrl+C` in the terminal to stop it.", [(None, "jupyter notebook")])],
 shot=("lab0", "What a working laptop prints. Small version numbers after 3.11 and 17 can differ."),
 fixes=[("`pyspark: command not found`", "The environment is not active. Run `cd ~/etl-course && source .venv/bin/activate`. Do this in every new terminal."),
        ("`JAVA_HOME is not set` or `Unable to locate a Java Runtime`", "Java is missing or not found. Repeat step 1 and open a new terminal."),
        ("`Python in worker has different version`", "Spark found another Python. Activate the environment, then run `export PYSPARK_PYTHON=python`."),
        ("`No space left on device`", "Installing Spark needs about 2 GB of free space for a short time. Clear some space and run the command again."),
        ("`Service 'SparkUI' could not bind on port 4040`", "Only a warning. Another Spark program is open, so this one uses port 4041.")]),
dict(id="databricks", lec=12, name="Databricks workspace", title="Get into Databricks",
 facts=[("Time", "10 minutes"), ("Install", "nothing, it runs in the browser"), ("Cost", "free, no card needed for Free Edition")],
 used="Lectures 12 to 21, 24 and 25",
 why="Databricks is a website, so there is no software to install. You need an account and one test query.",
 steps=[
 ("Choose how you will sign in", "**Course workspace:** open the invitation from your instructor and sign in with your college email.\n\n**Your own practice space:** sign up for [Databricks Free Edition](https://www.databricks.com/learn/free-edition). A workspace is made for you.", []),
 ("Find your way around", "Look at the menu on the left: Workspace, Catalog, Compute and the SQL Editor. Names can change a little between releases.", []),
 ("Run one notebook cell", "Choose **New**, then **Notebook**. Paste this and press `Shift+Enter`. The first run waits a little while compute starts.", [
  (None, 'df = spark.range(1000)\ndisplay(df.limit(5))\nprint("rows:", df.count())')]),
 ("Check that you can save a table", "Use a catalog and schema you are allowed to write to. In Free Edition this is usually `workspace.default`.", [
  (None, 'df.write.mode("overwrite").saveAsTable("workspace.default.setup_check")\nspark.table("workspace.default.setup_check").count()')])],
 shot=("dbx_catalog", "Catalog Explorer in a Databricks workspace. Screen from Microsoft's Databricks exercises (MIT licence)."),
 fixes=[("I cannot create a cluster in Free Edition", "Free Edition has serverless compute only. For labs that need a cluster, use the course workspace."),
        ("Compute stopped and will not start", "Free Edition has a daily limit. Your files are safe, and compute normally returns the next day."),
        ("`PERMISSION_DENIED` when you save a table", "You are writing to a schema you do not own. Use your own schema, or ask your instructor.")]),
dict(id="aws", lec=21, name="AWS command line", title="Install the AWS CLI",
 facts=[("Time", "15 minutes"), ("Disk", "about 300 MB"), ("Cost", "the tool is free, storage on AWS can be billed")],
 used="Lecture 21 and Project 2",
 why="The AWS CLI lets you create buckets and copy files from the terminal. The commands are the same on every laptop.",
 steps=[
 ("Install version 2", None, {
  "win": [("In the Ubuntu window from the first setup guide:", "sudo apt install -y unzip curl\ncurl \"https://awscli.amazonaws.com/awscli-exe-linux-$(uname -m).zip\" -o awscliv2.zip\nunzip -q awscliv2.zip\nsudo ./aws/install")],
  "mac": [(None, "brew install awscli")],
  "linux": [(None, "sudo apt install -y unzip curl\ncurl \"https://awscli.amazonaws.com/awscli-exe-linux-$(uname -m).zip\" -o awscliv2.zip\nunzip -q awscliv2.zip\nsudo ./aws/install")]}),
 ("Add the course profile", "Your instructor gives you an access key for the lab account. When asked, enter the key, the secret, region `ap-south-1` and output `json`.", [(None, "aws configure --profile etl-course")]),
 ("Check that it works", "The second command prints the account and user you are signed in as.", [(None, "aws --version\naws sts get-caller-identity --profile etl-course")]),
 ("No AWS account? Practise on your laptop", "`moto` is a small test copy of S3. Nothing leaves your laptop and nothing is billed. Start it in one terminal:", [
  (None, "cd ~/etl-course && source .venv/bin/activate\npip install 'moto[server]'\nmoto_server -p 5055"),
  ("In a second terminal, point the CLI at it:", "export AWS_ENDPOINT_URL=http://localhost:5055\nexport AWS_ACCESS_KEY_ID=test AWS_SECRET_ACCESS_KEY=test AWS_DEFAULT_REGION=ap-south-1\naws s3 mb s3://bazaarkart-practice\naws s3 ls")])],
 warn="Treat the secret key like a password. Never put it in a notebook, a Git commit, a screenshot or a chat message. If it leaks, tell your instructor at once so that it can be cancelled.",
 shot=("aws_cli", "The AWS CLI working against the local test copy of S3."),
 fixes=[("`The config profile (etl-course) could not be found`", "Run the second step again and check the spelling of the profile."),
        ("`InvalidClientTokenId`", "The key is wrong or was cancelled. Ask for a new one."),
        ("`AccessDenied`", "You are signed in, but your user may not do this. In Lecture 21 that is sometimes the point of the exercise.")]),
dict(id="airflow", lec=22, name="Airflow", title="Run Airflow on your laptop",
 facts=[("Time", "20 to 30 minutes"), ("Disk", "about 500 MB, or 6 GB with Docker"), ("Memory", "8 GB or more"), ("Cost", "free")],
 used="Lectures 22 to 28",
 why="Airflow does not run directly on Windows, so Windows users work in the Ubuntu window. We keep Airflow in its own environment, because it needs different library versions from Spark.",
 steps=[
 ("Install Airflow", "These commands are the same for Windows (in Ubuntu), macOS and Linux. The long link pins every library to a version that was tested together.", [
  (None, "mkdir -p ~/airflow-course/dags && cd ~/airflow-course\nuv venv --python 3.11 --seed .venv\nsource .venv/bin/activate\npip install \"apache-airflow==3.1.5\" --constraint \"https://raw.githubusercontent.com/apache/airflow/constraints-3.1.5/constraints-3.11.txt\"")]),
 ("Add a small DAG", "Save this as `~/airflow-course/dags/hello.py`.", [
  (None, 'from airflow.sdk import dag, task\n\n@dag(schedule=None, tags=["setup"])\ndef hello_bazaarkart():\n    @task\n    def say_hello():\n        print("Airflow works")\n    say_hello()\n\nhello_bazaarkart()')]),
 ("Start it", "Leave this terminal open. The first start takes about a minute.", [
  (None, "export AIRFLOW_HOME=~/airflow-course\nexport AIRFLOW__CORE__LOAD_EXAMPLES=False\nairflow standalone")]),
 ("Sign in and run the DAG", "Open [localhost:8080](http://localhost:8080). The user is `admin`. The password is in this file:", [
  (None, "cat ~/airflow-course/simple_auth_manager_passwords.json.generated"),
  ("Open **Dags**, switch on `hello_bazaarkart` and press **Trigger**. The run should turn green. Press `Ctrl+C` in the terminal to stop Airflow.", None)]),
 ("Optional: the Docker way", "The starter folders also have a `docker-compose.yaml`. To use it, install Docker, then run the commands on the first slide of the lecture. Close `airflow standalone` first, because both use port 8080.", {
  "win": [("Install [Docker Desktop](https://docs.docker.com/desktop/) and keep the WSL 2 option on. Then, in Ubuntu:", "docker run --rm hello-world")],
  "mac": [("Install [Docker Desktop](https://docs.docker.com/desktop/), open it once, then:", "docker run --rm hello-world")],
  "linux": [("Follow Docker's page for [Ubuntu](https://docs.docker.com/engine/install/ubuntu/), then:", "sudo docker run --rm hello-world")]})],
 shot=("af_list", "The Dags page. Yours will show hello_bazaarkart."),
 fixes=[("The DAG is not in the list", "Wait a minute, then run `airflow dags list-import-errors`. Check that `AIRFLOW_HOME` is set in this terminal."),
        ("`Address already in use` on port 8080", "Something else uses the port. Run `export AIRFLOW__API__PORT=8081` before starting, and open port 8081."),
        ("Tasks crash at once on a Mac", "Run `export OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES` and start Airflow again."),
        ("pip reports a version conflict", "You are in the Spark environment. Run `deactivate`, then activate the one in `~/airflow-course`.")]),
dict(id="quality", lec=25, name="Great Expectations and pytest", title="Add the testing libraries",
 facts=[("Time", "5 minutes"), ("Disk", "about 200 MB"), ("Cost", "free")],
 used="Lecture 25, the capstone and Lecture 29",
 why="Great Expectations checks data. pytest checks your code. Both go into the Spark environment you already have.",
 steps=[
 ("Install both", None, [(None, "cd ~/etl-course && source .venv/bin/activate\npip install \"great_expectations==1.*\" pyyaml pytest")]),
 ("In Databricks", "Install in the first cell of the notebook instead. It must be run again when compute restarts.", [(None, "%pip install great_expectations==1.* pyyaml")]),
 ("Check that it works", None, [(None, "python -c \"import great_expectations as gx; print(gx.__version__)\"\npytest --version")])],
 shot=("pytest", "pytest running four tests on a cleaning function."),
 fixes=[("`ModuleNotFoundError: great_expectations`", "The environment is not active, or in Databricks the first cell was not run."),
        ("`No module named 'transforms'` in pytest", "Run it as `python -m pytest` from the folder that holds your code.")]),
dict(id="kafka", lec=27, name="Kafka", title="Run Kafka on your laptop",
 facts=[("Time", "10 minutes"), ("Disk", "about 150 MB"), ("Needs", "Java 17 from the first guide"), ("Cost", "free")],
 used="Lecture 27",
 why="One small Kafka server is enough to see topics, partitions and offsets. It needs only Java, not Docker.",
 steps=[
 ("Download and unpack", None, [(None, "cd ~\ncurl -O https://archive.apache.org/dist/kafka/4.3.2/kafka_2.13-4.3.2.tgz\ntar -xzf kafka_2.13-4.3.2.tgz\ncd kafka_2.13-4.3.2")]),
 ("Prepare the storage folder", "Only the first time.", [(None, "bin/kafka-storage.sh format --standalone -t $(bin/kafka-storage.sh random-uuid) -c config/server.properties")]),
 ("Start the server", "Leave this terminal open. Wait for the line `Kafka Server started`.", [(None, "bin/kafka-server-start.sh config/server.properties")]),
 ("Check that it works", "In a second terminal:", [(None, "cd ~/kafka_2.13-4.3.2\nbin/kafka-topics.sh --bootstrap-server localhost:9092 --create --topic orders --partitions 3\nbin/kafka-topics.sh --bootstrap-server localhost:9092 --describe --topic orders")]),
 ("The Python library", "The producer and consumer in the lab use it.", [(None, "cd ~/etl-course && source .venv/bin/activate\npip install confluent-kafka")]),
 ("Using Docker instead", "The starter folder has a `docker-compose.yaml`, and the slides use it: `docker compose exec kafka kafka-topics.sh ...`. With the download above, leave out `docker compose exec kafka` and write `bin/kafka-topics.sh ...`. Run only one of the two, because both use port 9092.", [])],
 shot=("kafka", "Creating a topic, then reading the offsets of a consumer group."),
 fixes=[("`Connection to node -1 could not be established`", "The server is not running, or it is still starting. Look at the first terminal."),
        ("`Log directory is already formatted`", "The storage folder is ready from an earlier run. Go to the next step."),
        ("Start again with empty topics", "Stop the server, run `rm -r /tmp/kraft-combined-logs`, then prepare the storage folder again.")]),
]
BY_LEC = {g["lec"]: g for g in GUIDES}

def _t(s, inline):
    return "".join(f"<p>{inline(p)}</p>" for p in s.split("\n\n")) if s else ""

def _items(items, inline):
    return "".join((f"<p>{inline(n)}</p>" if n else "") + (f'<div class="cmd"><button type="button">Copy</button><pre>{html.escape(c)}</pre></div>' if c else "") for n, c in items)

def setup_page(g, course, inline, ver, screens):
    oses = any(isinstance(s[2], dict) for s in g["steps"])
    st = ""
    for k, (h, txt, items) in enumerate(g["steps"], 1):
        body = _t(txt, inline)
        if isinstance(items, dict):
            body += "".join(f'<div class="os" data-os="{o}"><h4>{OS[o]}</h4>{_items(items[o], inline)}</div>' for o in ALL)
        else: body += _items(items, inline)
        st += f'<li><h3>{html.escape(h)}</h3>{body}</li>'
    pick = ('<div class="pick" role="group" aria-label="Your laptop"><span>My laptop runs</span>' + "".join(f'<button type="button" data-os="{o}">{OS[o]}</button>' for o in ALL) + "</div>") if oses else ""
    facts = "".join(f"<div><b>{a}</b><span>{html.escape(b)}</span></div>" for a, b in g["facts"])
    fx = "".join(f"<dt>{inline(a)}</dt><dd>{inline(b)}</dd>" for a, b in g["fixes"])
    key, cap = g["shot"]
    others = "".join(f'<a href="../index.html#setup-{o["id"]}" target="_top"><b>Before L{o["lec"]}</b> {html.escape(o["name"])}</a>' for o in GUIDES if o is not g)
    warn = f'<div class="due">{inline(g["warn"])}</div>' if g.get("warn") else ""
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Setup: {html.escape(g["name"])} · {course}</title><link rel="stylesheet" href="../assets/pages.css?v={ver}"></head><body class="setup">
<div class="page"><p class="mod">Setup guide, before Lecture {g["lec"]}</p><h1>{html.escape(g["title"])}</h1><p class="sub">Used in {html.escape(g["used"])}</p>
<div class="facts">{facts}</div>{_t(g["why"], inline)}{warn}{pick}<ol class="steps">{st}</ol>
<h2>What you should see</h2><figure><a href="../assets/screens/{key}.webp" target="_blank"><img src="../assets/screens/{key}.webp" alt="{html.escape(screens[key]["alt"])}"></a><figcaption>{html.escape(cap)}</figcaption></figure>
<h2>If something goes wrong</h2><dl>{fx}</dl><p>Still stuck after 15 minutes? Send your instructor the command you ran and the full error text.</p>
<p class="go"><a href="../index.html#s{g["lec"]:02}" target="_top">Go to Lecture {g["lec"]}</a></p><h2>Other setup guides</h2><div class="others">{others}</div></div>
<script>
const B=[...document.querySelectorAll('.pick button')];
function os(o,save){{B.forEach(b=>b.setAttribute('aria-pressed',b.dataset.os===o));document.querySelectorAll('.os').forEach(d=>d.hidden=d.dataset.os!==o);if(save)try{{localStorage.setItem('etl-os',o)}}catch(e){{}}}}
let o=null;try{{o=localStorage.getItem('etl-os')}}catch(e){{}}
if(B.length){{B.forEach(b=>b.onclick=()=>os(b.dataset.os,1));os(o||(/Mac/.test(navigator.platform)?'mac':/Linux/.test(navigator.platform)&&!/Android/.test(navigator.userAgent)?'linux':'win'))}}
document.querySelectorAll('.cmd button').forEach(b=>b.onclick=async()=>{{const p=b.nextElementSibling;try{{await navigator.clipboard.writeText(p.textContent);b.textContent='Copied'}}catch(e){{getSelection().selectAllChildren(p);b.textContent='Selected'}}setTimeout(()=>b.textContent='Copy',1500)}});
</script></body></html>'''
