---
name: api-recon-and-docs
description: >-
  API reconnaissance and documentation review playbook. Use when discovering endpoints, schemas, versions, OpenAPI specs, hidden docs, and surface area for API testing.
---

# SKILL: API Recon and Docs — Endpoints, Schemas, and Version Surface

## Evidence threshold

Record endpoint/schema provenance, method, authentication, identifiers, role/tenant boundaries, and reachable versions. Documentation or an old route alone is not a vulnerability; scope and sensitive exposure must be established separately.


## 1. PRIMARY GOALS

1. Discover all reachable API entrypoints.
2. Extract schemas, optional fields, and role differences.
3. Identify old versions, mobile paths, GraphQL endpoints, and undocumented parameters.

## 2. RECON CHECKLIST

### JavaScript and client mining

```bash
curl https://target/app.js | grep -oE '(/api|/rest|/graphql)[^"'\'' ]+' | sort -u
```

### Common documentation and schema paths

```text
/swagger.json
/openapi.json
/api-docs
/v2/api-docs
/v3/api-docs
/swagger-ui.html
/swagger-resources
/docs
/.well-known/
/graphql
/gql
```

Library defaults differ: springfox serves `/api-docs` (Swagger 1.x) and `/v2/api-docs` (2.0); springdoc serves `/v3/api-docs`, `/v3/api-docs.yaml`, and `/swagger-ui.html` ([springfox](https://springfox.github.io/springfox/docs/current/), [springdoc](https://springdoc.org/getting-started.html)). Both paths are overridable by config, so a miss is not conclusive.

API-aware route brute force with parameterized-route wordlists built from internet-wide Swagger scans: [kiterunner](https://github.com/assetnote/kiterunner) (`kr scan target.com -A=apiroutes-210228:20000 -x 10`).

### Version and product drift

```text
/api/v1/
/api/v2/
/api/mobile/v1/
/legacy/
```

## 3. WHAT TO EXTRACT FROM DOCS

- optional and undocumented fields
- admin-only request examples
- deprecated endpoints that may still be active
- schema hints like `additionalProperties: true`
- parameter names tied to filtering, sorting, IDs, roles, or tenancy

## 4. NEXT ROUTING

| Finding | Next Skill |
|---|---|
| Object IDs or writable roles | [BOLA](../api-authorization-and-bola/SKILL.md) |
| JWT signature/key/claims | [JWT](../jwt-oauth-token-attacks/SKILL.md) |
| OAuth/OIDC flow binding | [OAuth/OIDC](../oauth-oidc-misconfiguration/SKILL.md) |
| GraphQL or hidden fields | [GraphQL](../graphql-and-hidden-parameters/SKILL.md) |
| State/workflow defect | [Business logic](../business-logic-vulnerabilities/SKILL.md) |

## Solving decisions

For unclear prerequisites or failed attempts, use [diagnostics](./references/diagnostics.md). Read the [worked case](./references/worked-cases.md) when a change of approach needs an example; recheck its assumptions.
