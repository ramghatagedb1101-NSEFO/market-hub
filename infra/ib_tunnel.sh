#!/usr/bin/env bash
# IBKR prices for a GitHub job (23 Dec 2026, hub/sources/ibkite.py): an SSH tunnel from the runner's 127.0.0.1:4002 to
# the IB gateway on the trading machine (its own 127.0.0.1:4002, so the gateway sees a local connection). Needs
# ORACLE_SSH_KEY. Never fails the job: without the tunnel the job carries on with Kite (if logged in) as before.
set -u
[ -n "${ORACLE_SSH_KEY:-}" ] || { echo "::warning::no ORACLE_SSH_KEY: IBKR prices not available"; exit 0; }
mkdir -p ~/.ssh
printf '%s\n' "$ORACLE_SSH_KEY" > ~/.ssh/oracle.key
chmod 600 ~/.ssh/oracle.key
if ssh -i ~/.ssh/oracle.key -o StrictHostKeyChecking=accept-new -o ServerAliveInterval=30 -o ExitOnForwardFailure=yes \
       -o ConnectTimeout=20 -f -N -L 4002:127.0.0.1:4002 ubuntu@130.210.31.37; then
  for i in 1 2 3 4 5; do
    if (exec 3<>/dev/tcp/127.0.0.1/4002) 2>/dev/null; then
      echo "IBKR tunnel up"; echo "IB_PORT=4002" >> "${GITHUB_ENV:-/dev/null}"; exit 0
    fi
    sleep 1
  done
fi
echo "::warning::IBKR tunnel could not be opened: Kite only for this run"
exit 0
