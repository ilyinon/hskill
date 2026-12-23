# Nginx `proxy_pass` variable host injection

Use when a supplied or recovered Nginx config has a variable in `proxy_pass`
and the upstream host is a fixed name extended by a regex capture or path:

```nginx
resolver 127.0.0.11 ipv6=off;

location ~ /dir_enum(.*) {
    proxy_pass http://web-serveur-ch94-apache$1;
}
```

A `resolver` plus a variable makes Nginx resolve the host at request time.
Do not stop at "the host is fixed"; the suffix can change which address the
fixed name resolves to.

## Parser boundary

Nginx parses the URL host as the bytes from its start up to the first `:`,
`/`, or `?`:

- `:` controls the upstream port;
- `/` or `?` starts the upstream path;
- `@` and `#` are not userinfo delimiters here and remain part of the host,
  so `/dir_enum@127.0.0.1:80/uploads/` usually resolves an invalid name and
  returns `502`;
- any other bytes captured by `$1` extend the hostname itself. The result is
  still a DNS lookup, not a host override.

## Test the host suffix first

When the target has a loopback-only location such as
`/uploads/ { allow 127.0.0.1; deny all; autoindex on; }`, or another internal
service, make Nginx resolve the extended name to `127.0.0.1`:

```text
/prefix.127.0.0.1.nip.io/uploads/
/prefix.127.0.0.1.sslip.io/uploads/
```

The evaluated upstream becomes
`http://web-serveur-ch94-apache.127.0.0.1.nip.io`, which Docker's embedded DNS
(`127.0.0.11`) forwards to upstream DNS. Wildcard DNS returns `127.0.0.1`, so
Nginx proxies to itself over loopback. The new connection has source
`127.0.0.1`, satisfying the `/uploads/` allow rule; `autoindex on` then lists
the directory and backup configs may contain the flag.

Check the mechanism with paired controls before expanding:

- `/prefix.localhost/uploads/` or a random NXDOMAIN suffix returns `502`
  when DNS fails;
- the wildcard suffix returns `200` or the protected content;
- changing only the suffix changes the destination, not the request path.

If external DNS is unavailable, try a hostname already resolving to loopback
or use a DNS rebinding/wildcard service reachable from the target. The trick
needs a variable in `proxy_pass`, a configured runtime resolver, and working
DNS egress. Without a variable, Nginx resolves a literal upstream only at
startup.

## Do not waste probes

After proving the parser boundary, test the wildcard DNS suffix before
enumerating the upstream container's files, ports, virtual hosts, or alias
paths. A separate upstream with an empty document root is a decoy: `502` on
`@host` does not prove the host cannot be redirected, only that userinfo is
not parsed.
