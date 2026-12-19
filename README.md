# PrepForge

Responsive PBC interview preparation platform: 50 DSA problems, pattern filters, company tracks, core CS, system design, mock timer, roadmap, notes and coding editor. Browser localStorage stores progress and drafts.

## Hosted version
Run `python3 server.py` and open localhost:8080. Railway uses the Dockerfile and injects PORT. Health check: /health.

The web service never executes submitted code locally. To enable the optional remote compiler, configure a trusted, isolated Judge0 instance supporting wait=true and language IDs 62 (Java), 54 (C++), 71 (Python). Set JUDGE0_URL, optional JUDGE0_TOKEN, and a strong RUNNER_ACCESS_CODE in Railway variables. Never put secrets in GitHub. The IDE asks for the access code when submitting. Without configuration, editing and saving remain available; execution is disabled.

Company practice questions are representative, not verified leaked questions. Progress is stored per browser.
