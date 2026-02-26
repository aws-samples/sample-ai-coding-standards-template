# checkov:skip=CKV_DOCKER_2:CI/CD build image - HEALTHCHECK not applicable for build containers
# checkov:skip=CKV_DOCKER_3:CI/CD build image - runs as root for package installation, not a production container
FROM ubuntu:noble

# Set pipefail for safer pipe handling
SHELL ["/bin/bash", "-o", "pipefail", "-c"]

ARG PYTHON_VERSION=3.11
ARG NODEJS_VERSION=24
ARG GOLANG_VERSION=1.25.4
ENV NODE_MAJOR=${NODEJS_VERSION}

ENV DEBIAN_FRONTEND=noninteractive
ENV TZ="America/New_York"

# hadolint ignore=DL3008
RUN apt-get update && apt-get upgrade -yqq \
    && apt-get install -yqq --fix-missing --no-install-recommends tzdata locales language-pack-fr software-properties-common rsync zip unzip curl gcc cron musl-dev libffi-dev rustc cargo libc-dev make libssl-dev ca-certificates curl gnupg git \
    && apt-get clean -y \
    && dpkg-reconfigure locales \
    && rm -rf /var/lib/apt/lists/*

# Install NodeJS
# hadolint ignore=DL3008
RUN mkdir -p /etc/apt/keyrings \
    && curl -fsSL https://deb.nodesource.com/gpgkey/nodesource-repo.gpg.key | gpg --dearmor -o /etc/apt/keyrings/nodesource.gpg \
    && echo "deb [signed-by=/etc/apt/keyrings/nodesource.gpg] https://deb.nodesource.com/node_$NODE_MAJOR.x nodistro main" | tee /etc/apt/sources.list.d/nodesource.list \
    && apt-get update \
    && apt-get install -yqq --fix-missing --no-install-recommends nodejs \
    && npm config set cache /tmp/.npm --global \
    && apt-get clean -y \
    && rm -rf /var/lib/apt/lists/*

# Install Playwright and Chromium deps
# Install a specific version to match frontend package.json
# hadolint ignore=DL3016
RUN npm install -g @playwright/test@1.56.0 \
    && npx playwright install --with-deps chromium

# Install Python 3
# hadolint ignore=DL3008,DL3013
RUN add-apt-repository ppa:deadsnakes/ppa -y \
    && apt-get install -yqq --fix-missing --no-install-recommends python${PYTHON_VERSION} python${PYTHON_VERSION}-dev python${PYTHON_VERSION}-distutils python${PYTHON_VERSION}-venv python-is-python3 \
    && apt-get clean -y \
    && rm -rf /var/lib/apt/lists/* \
    && curl -sS https://bootstrap.pypa.io/get-pip.py | python${PYTHON_VERSION} \
    && pip install --no-cache-dir --upgrade pip \
    && update-alternatives --install /usr/bin/python python /usr/bin/python${PYTHON_VERSION} 1 \
    && update-alternatives --install /usr/bin/python3 python3 /usr/bin/python${PYTHON_VERSION} 1

# Install GoLang
RUN curl -LO https://go.dev/dl/go${GOLANG_VERSION}.linux-amd64.tar.gz \
    && tar -C /usr/local -xzf go${GOLANG_VERSION}.linux-amd64.tar.gz \
    && rm go${GOLANG_VERSION}.linux-amd64.tar.gz
ENV PATH="/usr/local/go/bin:${PATH}"

# Install AWS CLI v2
RUN curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip" \
    && unzip -qq awscliv2.zip \
    && ./aws/install \
    && rm awscliv2.zip

# Install AWS CDK
# hadolint ignore=DL3016
RUN npm install -g aws-cdk

# Install uv
RUN curl -LsSf https://astral.sh/uv/install.sh | sh \
    && cp /root/.local/bin/uv /usr/local/bin/uv \
    && cp /root/.local/bin/uvx /usr/local/bin/uvx

# Install Taskfile.dev
RUN sh -c "$(curl --location https://taskfile.dev/install.sh)" -- -d -b /usr/local/bin

# Install hadolint (Dockerfile linter)
RUN curl -L https://github.com/hadolint/hadolint/releases/download/v2.14.0/hadolint-Linux-x86_64 -o /usr/local/bin/hadolint \
    && chmod +x /usr/local/bin/hadolint

# Install Gitlab Dev AWS Creds Vendor
COPY --chown=root:root tests/gitlab/aws-creds-vendor /usr/local/bin/
