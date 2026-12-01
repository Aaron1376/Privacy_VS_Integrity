# Reference architecture, data flow and trust boundaries

```mermaid
flowchart LR
    subgraph CLIENT["CLIENT BOUNDARY (fully untrusted)"]
        D[(Cached keystrokes)] --> LT[Local training]
        LT --> CL[Clip update to norm C]
    end
    subgraph AGG["AGGREGATION BOUNDARY (server sees only the sum)"]
        CL --> SA[Secure aggregation]
        SA --> NZ[Add Gaussian noise z*C]
    end
    subgraph SRV["SERVER"]
        NZ --> UP[Update global model]
        UP --> EV[Evaluate + release gate]
    end
    EV -->|release| REL{{RELEASE BOUNDARY: model becomes public to every device}}
    REL --> CLIENT
    SEL[Cohort selection + device eligibility] --> LT
    UP -. global model .-> SEL
```

## Round steps
1. Server selects an eligible cohort. 2. Global model is sent. 3. Each client trains on local text. 4. Client clips its update. 5. Secure aggregation reveals only the sum. 6. Server adds calibrated noise and updates the model. 7. Evaluation and release to the whole fleet.

## Trust boundaries
- **Client boundary:** untrusted; the adversary may control the device end to end.
- **Aggregation boundary:** hides individual updates *from the server by design*.
- **Release boundary:** converts a privately trained model into a public artifact. Anything memorized is extractable by anyone who holds the model [24].

## The structural tension (annotated on steps 4-6)
Steps 5 and 6 protect users from the server. In doing so they remove the server's view of step 4, which is where a malicious contribution originates. Update-level anomaly detection (norm, cosine, Krum-style rules) needs exactly the visibility that secure aggregation removes. `src/pvi/defenses.py` encodes this: every inspecting rule is listed in `INSPECTING`, and `src/pvi/fl.py` refuses to run them unless `secagg == "none"`.

## Mapping to code
| Architecture element | Code |
|---|---|
| Cohort selection | `fl.run_federation` (uniform sampling) |
| Local training | `model.local_train` |
| Clip | `defenses.clip_update` |
| Secagg visibility | `FLConfig.secagg` in `fl.py` |
| Noise + accounting | `fl.run_federation`, `privacy.py` |
| Release gate / canary check | `metrics.canary_exposure`, `probes/canary.py` |
