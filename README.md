# PrepForge

Responsive PBC interview preparation platform: 4,079 catalog entries (4,029 LeetCode metadata records + 50 native DSA problems), pattern filters, company tracks, core CS, system design, mock timer, roadmap, notes and coding editor. Browser localStorage stores progress and drafts.

## Hosted version
Run `python3 server.py` and open localhost:8080. Railway uses the Dockerfile and injects PORT. Health check: /health.

The web service never executes submitted code locally. To enable the optional remote compiler, configure a trusted, isolated Judge0 instance supporting wait=true and language IDs 62 (Java), 54 (C++), 71 (Python). Set JUDGE0_URL, optional JUDGE0_TOKEN, and a strong RUNNER_ACCESS_CODE in Railway variables. Never put secrets in GitHub. The IDE asks for the access code when submitting. Without configuration, editing and saving remain available; execution is disabled.

Company practice questions are representative, not verified leaked questions. Progress is stored per browser.

## Catalog V2
4,029 unique external problem IDs: 3,248 free, 781 premium. Titles, slugs, difficulty, tags and snapshot acceptance rates from https://github.com/nazanindev/leetcode-solution-map (data/problems.json blob 4702023418d54bd944f99451aa254e17f12c7068), MIT license included in CATALOG-LICENSE.txt. LeetCode owns its problem content; this project is independent and links to the original. No external statements or proprietary tests are copied. External progress is self-reported; native cases can be judged when a remote sandbox is configured. Pattern categories are heuristics. No premium access is bypassed. The catalog is a snapshot, not a live sync. All data and drafts are browser-local.
