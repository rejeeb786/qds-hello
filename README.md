# qds-hello

A one-page app for the QDS session: the QDS logo, "Hi team", which pod answered, its IP, your IP as the router saw it, and the public IP the pod uses to go out.

```bash
oc new-project hello-team
oc new-app https://github.com/rejeeb786/qds-hello --name hello
oc expose service/hello
oc get route hello
```

Or, without a build: `oc new-app ghcr.io/rejeeb786/qds-hello:latest --name hello`

Try: `oc scale deploy/hello --replicas=3`, then open the route in a private window. `/json` gives the same facts as JSON.
