# Ubuntu 24.04 VPS for Railway

Ubuntu 24.04 LTS container with:
- **SSH** server (root login, password from `ROOT_PASSWORD`)
- **Web terminal** (ttyd) on `$PORT` (default 7681) at `/`

## Env
| Var | Default | Meaning |
|---|---|---|
| `ROOT_PASSWORD` | `railway` | root password |
| `PASSWORD` | falls back to ROOT_PASSWORD | web terminal password |
| `USERNAME` | `root` | web terminal + ssh user |
| `PORT` | `7681` | ttyd HTTP port (Railway injects) |

## SSH note
Railway has no public port 22 by default — enable **TCP Proxy** on the service
(Settings → Networking → TCP Proxy, target port `22`) and Railway injects
`RAILWAY_TCP_PROXY_DOMAIN` / `RAILWAY_TCP_PROXY_PORT`.
