# Cloud-native unauthenticated interfaces: Docker, etcd, Solr

Read after discovery flags 2375/2376, 2379, or 8983 (port catalog: [01-discovery-port-scanning](./01-discovery-port-scanning.md)); legacy service ports live in [PORT_SERVICE_MATRIX](../PORT_SERVICE_MATRIX.md). For each service: confirm unauthenticated reachability first, then separate read-only disclosure from write/admin capability before proposing any follow-on.

## Docker daemon API — 2375 / 2376

The daemon runs as `root` unless rootless mode is enabled, so API control means host control. Official docs: Docker lets a container bind-mount the host `/` and alter the host filesystem "without any restriction" — daemon access therefore implies host root. Current engines refuse unauthenticated TCP connections at startup (deprecated per the docs), so a reachable plaintext 2375 signals an old engine or deliberate configuration — candidate, verify against target version. Even firewalled from the network, the endpoint stays reachable from containers on the host.

Read-only checks:

```bash
curl -s http://TARGET:2375/version     # engine + API version
curl -s http://TARGET:2375/info        # containers, images, kernel/cgroup info
curl -s http://TARGET:2375/containers/json
```

Capability tiers: `/version` + `/info` = unauthenticated disclosure; container create/start = root-equivalent (administrative follow-on, requires approval — e.g., mounting host root into a container). Port 2376 normally requires TLS client certificates; test `--tlsverify` misconfiguration before assuming writability.

## etcd — 2379

Official docs: etcd "doesn't enable RBAC based authentication or the authentication feature in the transport layer by default to reduce friction for users getting started"; an etcd cluster without security features "can expose its data to any clients." Kubernetes stores all cluster state and Secrets here, making exposed etcd a high-impact target.

```bash
curl -s http://TARGET:2379/version                              # version, no auth needed
curl -s 'http://TARGET:2379/v2/keys/?recursive=true'            # v2 store, if the v2 API is enabled
ETCDCTL_API=3 etcdctl --endpoints=http://TARGET:2379 get / --prefix   # full v3 dump when auth is disabled
```

Reads of `/registry/secrets.*` = cluster-wide secret disclosure. PUT/DELETE = cluster takeover; treat as an administrative capability requiring approval, not a free follow-on.

## Apache Solr — 8983

The official threat model states authentication + authorization plugins are "pluggable, off by default", that off-by-default is the insecure default, and that an unauthenticated Solr must never be exposed to an untrusted network. Without auth, the admin/config APIs let a caller reconfigure Solr and load code — by design for a trusted operator, and the project's #1 real-world incident class.

```bash
curl -s 'http://TARGET:8983/solr/admin/info/system?wt=json'                  # JVM, file paths, system properties
curl -s 'http://TARGET:8983/solr/admin/cores?action=STATUS&wt=json'          # cores and collections
curl -s 'http://TARGET:8983/solr/CORE/select?q=*:*&rows=0&wt=json'           # indexed data read
```

Config API writes and package installs = code loading (administrative follow-on, requires approval). Recent advisories (ZooKeeper endpoint authorization bypass disclosing `security.json`; RuleBasedAuthorizationPlugin bypasses) are tracked at <https://solr.apache.org/security.html> — candidate, verify against target version.

## Sources

- Docker Engine security — daemon attack surface: <https://docs.docker.com/engine/security/>
- etcd v3.5 transport security model: <https://etcd.io/docs/v3.5/op-guide/security/>
- Apache Solr threat model: <https://github.com/apache/solr/blob/main/THREAT_MODEL.md>