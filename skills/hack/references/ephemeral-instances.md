# Work with a platform-provided instance

Use when the task supplies an instance you did not create: a training or lab
platform starts a container on demand and hands you a host and port. The
instance has its own lifecycle; treat its readiness as observed state, not as
something your retries control.

## The published endpoint is the contract

Take the endpoint (host, port, credentials) from the platform's status output
and use exactly that. What runs inside the container — proxy labels, internal
service ports, config files — describes internals, not what is published. A
helper port that never answers is not a failure signal; restart nothing
because of it.

## Cold start is minutes, not seconds

After the platform reports the container running, the service inside can still
take minutes to bind and answer. Early `connection refused` or timeouts are
expected in that window. Poll the published endpoint at a fixed short interval
for at least the platform's startup time — commonly up to ten minutes — before
calling the endpoint broken. Keep the polling loop inside one command with a
deadline; a poll loop ending is not a verdict that the service is down.

## Restart is the most expensive move

A restart replaces the container: the published port usually changes, saved
sessions and cookies may stop working, and the cold-start clock starts over.
Restart only when the status output no longer lists your container, or the
published endpoint stays dead well past the cold-start window while status
still claims it runs. After any restart, re-read the status output and update
every saved URL, jar, and header before the next request.

## Renew instead of recreate

If the instance has a time-to-live, extend it with the platform's renew action
when the clock runs low; do not recreate the instance to reset a slow service.
Record the container creation time so you can tell a slow start from a dead
instance, and record every endpoint change in your working notes.
