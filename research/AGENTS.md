# Research scope

Keep experiments isolated under research/. Do not invoke the production entrypoint or deployment. Use only public, keyless inputs for F001. Never commit credentials, local caches, database files or raw exports. Record source, units, issue time when known, collection time and delivery time. Keep post-event diagnostics separate from pre-auction forecasts.

Run python -m unittest discover -s research/tests -v from the repository root. Document the baseline and counterexamples in EXPERIMENTS.md. Keep the original blind guide separate from observed outcomes.
