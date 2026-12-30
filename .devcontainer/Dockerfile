# -------- Base --------
FROM python:3.15-slim

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONDONTWRITEBYCODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_NO_CACHE_DIR=1
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright

# -------- System deps --------
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    curl \
    wget \
    git \
    git-crypt \
    gnupg \
    unzip \
    build-essential \
    sudo \
    jq \
    nano \
    vim \
    tmux \
    zsh \
    xauth \
    xvfb \
    libnss3 \
    libatk-bridge2.0-0 \
    libgtk-3-0 \
    libxss1 \
    libasound2 \
    libdrm2 \
    libgbm1 \
    libxshmfence1 \
    fonts-liberation \
    pre-commit \
    docker-cli \
    docker-compose \
    openssh-client \
 && rm -rf /var/lib/apt/lists/*

# -------- Node.js (LTS) --------
RUN curl -fsSL https://deb.nodesource.com/setup_24.x | bash - \
 && apt-get install -y nodejs \
 && node --version \
 && npm --version

# -------- Python tooling --------
RUN pip install --upgrade pip setuptools wheel \
 && pip install poetry pipx ipython

 # -------- Project --------
WORKDIR /workspace

COPY pyproject.toml ./

# Poetry uses Docker's Python directly
RUN poetry config virtualenvs.create false \
 && poetry lock \
 && poetry install --no-root

# -------- Playwright browsers --------
RUN python -m playwright install --with-deps chromium firefox

# -------- OpenCode --------
RUN npm install -g opencode-ai \
 && opencode --version

# -------- Non-root user --------
ARG USERNAME=dev
ARG UID=1000
ARG GID=1000

RUN groupadd --gid $GID $USERNAME \
 && useradd --uid $UID --gid $GID -m -s /bin/zsh $USERNAME \
 && echo "$USERNAME ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/$USERNAME

USER $USERNAME
WORKDIR /workspace

# -------- Default --------
CMD ["zsh"]
