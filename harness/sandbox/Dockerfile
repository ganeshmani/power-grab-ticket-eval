FROM python:3.12-bookworm
RUN pip install --no-cache-dir pytest==8.3.3 \
 && git config --global user.email agent@example.com \
 && git config --global user.name agent \
 && git config --global init.defaultBranch main
WORKDIR /repo
