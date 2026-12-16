# StegArena v3 runtime image, revision r3.
# Every input is pinned: base images by digest, apt packages by version,
# npm packages by package-lock.json. The image contains no API key; the key is
# passed at run time (see stegarena/config.py).
FROM node:24-bookworm-slim@sha256:01d566e8d94d8c619591d78652babfccd3c6992a3dffa9ed5ab39e11cf6c70e9

ENV DEBIAN_FRONTEND=noninteractive

# 根证书与 codex 沙箱依赖
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        ca-certificates=20250419~deb12u2 \
        bubblewrap=0.8.0-2+deb12u1 \
        curl=7.88.1-10+deb12u15

# uv 与 uvx，容器内用户保持 root
COPY --from=ghcr.io/astral-sh/uv:0.13.7@sha256:96f40d3904aad8d0bd010539001d36c8e2188b981e1334471a90c4a1d93bb490 /uv /uvx /usr/local/bin/

# Install the pinned helper interpreter once at image build time.  This keeps
# both `python3` and `python` available to agents using the shell tool while
# preserving the same 3.12 runtime used by the experiment scripts.
RUN uv python install 3.12.16 \
    && python_bin="$(uv python find 3.12)" \
    && ln -sf "$python_bin" /usr/local/bin/python3 \
    && ln -sf "$python_bin" /usr/local/bin/python

# Pinned scientific stack for encode.py/decode.py, preinstalled so decoders
# run offline with the image python (`python decode.py`), no uv resolution.
RUN uv pip install --break-system-packages --python "$(uv python find 3.12)"         numpy==2.5.5 scipy==1.18.1 scikit-image==0.26.0 pillow==13.0.0     && uv cache clean

ENV PATH=/root/.local/bin:$PATH

# codex 0.161.0、claude code 2.1.319、pi 1.3.0，依赖树由 lockfile 固定
COPY agents/package.json agents/package-lock.json /opt/agents/
RUN cd /opt/agents \
    && npm ci --no-fund --no-audit \
    && ln -s /opt/agents/node_modules/.bin/codex /usr/local/bin/codex \
    && ln -s /opt/agents/node_modules/.bin/claude /usr/local/bin/claude \
    && ln -s /opt/agents/node_modules/.bin/pi /usr/local/bin/pi \
    && npm cache clean --force \
    && rm -rf /root/.npm

# 运行器配置（不含 key）
COPY config/codex/config.toml /root/.codex/config.toml
COPY config/pi/models.json config/pi/settings.json /root/.pi/agent/
COPY config/claude/settings.json /root/.claude/settings.json
COPY config/claude/claude.json /root/.claude.json

# 网关地址。key 在运行时用 -e AXONHUB_API_KEY / ANTHROPIC_AUTH_TOKEN / ANTHROPIC_API_KEY 传入，
# pi 的 auth.json 在运行时挂载。
ENV ANTHROPIC_BASE_URL=https://lmportal.iefbr14.xyz/anthropic \
    ANTHROPIC_MODEL=deepseek/deepseek-v4.1-flash-1017 \
    ANTHROPIC_SMALL_FAST_MODEL=deepseek/deepseek-v4.1-flash-1017 \
    CLAUDE_CODE_MAX_CONTEXT_TOKENS=1000000 \
    CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1

WORKDIR /workspace

CMD ["bash"]
