#!/usr/bin/env bash
# gcloud CLI を入れるローカル feature。
#
# なぜ必要か: app/agent.py と app/retrieval.py は Vertex AI を ADC（gcloud auth application-default login
# のログイン情報）で呼ぶ。gcloud を手で入れていると、コンテナを作り直したときに消えてしまうので、
# devcontainer の feature としてビルド時に入れる。
#
# なぜ公開されている feature を使わないか: ghcr.io/dhoeric/features/google-cloud-cli は apt-key を使うが、
# ベースイメージ（Debian 13 trixie）には apt-key がなく、ビルドが失敗する。そこで Google の公式手順
# （鍵を gpg --dearmor で keyring に置き、signed-by で指定する方式）で入れる。
# Google の apt リポジトリには amd64 と arm64 の両方のパッケージがあるので、Mac（Apple Silicon）でも動く。
set -euo pipefail

export DEBIAN_FRONTEND=noninteractive

apt-get update -y
apt-get install -y --no-install-recommends apt-transport-https ca-certificates gnupg curl

curl -fsSL https://packages.cloud.google.com/apt/doc/apt-key.gpg \
    | gpg --dearmor --yes -o /usr/share/keyrings/cloud.google.gpg
echo "deb [signed-by=/usr/share/keyrings/cloud.google.gpg] https://packages.cloud.google.com/apt cloud-sdk main" \
    > /etc/apt/sources.list.d/google-cloud-sdk.list

apt-get update -y
# 版は固定しない。gcloud は ADC のログインにしか使わず、アプリの Python 依存（uv.lock）とは独立しているため
apt-get install -y --no-install-recommends google-cloud-cli

# イメージを小さく保つため apt のキャッシュを消す
rm -rf /var/lib/apt/lists/*

# devcontainer.json の mounts で ~/.config/gcloud に名前付きボリュームを重ねる。イメージにこのディレクトリが
# ないと、Docker は新しいボリュームを root の所有で作るので、vscode ユーザーの gcloud がログイン情報を書けない。
# 先に作業ユーザーの所有で作っておくと、空のボリュームを初めてマウントするときに Docker がこの所有者を引き継ぐ。
# _REMOTE_USER / _REMOTE_USER_HOME は devcontainer の feature の実行時に渡される変数（未設定なら vscode を使う）
REMOTE_USER="${_REMOTE_USER:-vscode}"
REMOTE_HOME="${_REMOTE_USER_HOME:-/home/${REMOTE_USER}}"
mkdir -p "${REMOTE_HOME}/.config/gcloud"
chown -R "${REMOTE_USER}:" "${REMOTE_HOME}/.config"
