# PrepForge

Responsive PBC interview preparation platform: 4,079 catalog entries (4,029 LeetCode metadata records + 50 native DSA problems), pattern filters, company tracks, core CS, system design, mock timer, roadmap, notes and coding editor. Browser localStorage stores progress and drafts.

## Hosted version
Run `python3 server.py` and open localhost:8080. Railway uses the Dockerfile and injects PORT. Health check: /health.

The web service never executes submitted code locally. To enable the optional remote compiler, configure a trusted, isolated Judge0 instance supporting wait=true and language IDs 62 (Java), 54 (C++), 71 (Python). Set JUDGE0_URL, optional JUDGE0_TOKEN, and a strong RUNNER_ACCESS_CODE in Railway variables. Never put secrets in GitHub. The IDE asks for the access code when submitting. Without configuration, editing and saving remain available; execution is disabled.

Company practice questions are representative, not verified leaked questions. Progress is stored per browser.

## Catalog V2
4,029 unique external problem IDs: 3,248 free, 781 premium. Titles, slugs, difficulty, tags and snapshot acceptance rates from https://github.com/nazanindev/leetcode-solution-map (data/problems.json blob 4702023418d54bd944f99451aa254e17f12c7068), MIT license included in CATALOG-LICENSE.txt. LeetCode owns its problem content; this project is independent and links to the original. No external statements or proprietary tests are copied. External progress is self-reported; native cases can be judged when a remote sandbox is configured. Pattern categories are heuristics. No premium access is bypassed. The catalog is a snapshot, not a live sync. All data and drafts are browser-local.

## V3 studio
75 native exercises (25 new scenario-based), 175 public examples. Monaco 0.52.2 (CDN) provides language highlighting and local completion suggestions, not full Java/C++ language servers. Pyodide 0.27.7 runs Python in a browser worker, not a secure server-side judge. Java/C++ require remote Judge0 configuration. External entries support personal cases and link to official submission; selected entries link to original native variants. CDN access is required for enhanced editor and Python runtime. Native judge cases are public practice tests.

## V4 question details
75 native exercises, 225 public cases, explicit constraints, explanations and progressive hints. 57 independent study guides for selected external problems (171 original illustrative examples). The other 3,972 external catalog entries remain links only. External examples are function-style and not official judge inputs. Use Detailed practice filter to access all 132 detailed entries. External submissions open the official site. No proprietary problem statement or official test suite is copied.

## Compiler setup (personal or shared)
Java/C++: subscribe to Judge0 CE at https://rapidapi.com/judge0-official/api/judge0-ce after reviewing current limits and charges. In the workspace choose Java/C++, click Connect compiler and enter your own X-RapidAPI-Key. The key exists only in current-tab JavaScript memory and is forwarded by the HTTPS server to the fixed judge0-ce.p.rapidapi.com endpoint; it is not persisted. Run uses one submission; native Submit uses three, and polling consumes additional requests. Provider quota/pricing applies. Do not submit confidential source/input. For a shared compiler, set Railway secrets RAPIDAPI_KEY and a strong RUNNER_ACCESS_CODE; optionally set ALLOW_PERSONAL_COMPILER_KEY=false. Existing JUDGE0_URL and JUDGE0_TOKEN self-hosted integration remains supported. No arbitrary code runs on the web server. A key connection is not a verified compiler test until a real execution succeeds.

## System Design Academy
84 original study entries: 28 HLD, 18 LLD and 38 foundations. Each includes a prompt, answer, illustrative flow, concrete example, trade-offs and two follow-up Q&As; HLD includes capacity assumptions, APIs and data models; LLD includes object responsibilities and Java-style interfaces. Company groupings are recommended domain-based preparation, not verified historical questions. References: https://github.com/donnemartin/system-design-primer, https://www.amazon.jobs/content/en-gb/how-we-hire/interview-prep/software-development-topics, https://careers.microsoft.com/v2/global/en/hiring-tips/technical-interviewing. Search, filters, notes, bookmarks and study progress are browser-local.

Compiler update: personal key is now stored in sessionStorage for the current tab across page reloads, removed on Disconnect; it is not persisted in localStorage. Page scripts can access sessionStorage; a restricted/quota-limited key is recommended. For cross-session shared access, configure the Railway secrets RAPIDAPI_KEY and RUNNER_ACCESS_CODE once. A valid provider credential and subscription are still required; no paid API has been activated.

## V6: System Design reference solutions
All 18 existing LLD topics now have self-contained Java 13-compatible teaching implementations (Main.java), deterministic demos, expected output, scope and limitations, design patterns and edge cases. Copy/download or load into the Java playground (online execution still needs configured compiler). GitHub Actions verification run 50766620528 compiled and ran all 18 demos using javac --release 13 and compared stdout. Run `python3 verify_design.py` locally with JDK 13+ to repeat. This verifies the provided demos, not exhaustive edge-case correctness. Examples are in-memory simulations, not production implementations. All 28 existing HLD topics now include topic-specific NFR/SLO assumptions, component responsibilities, request sequence, logical schema, API examples, sizing, four failure scenarios, security, architectural alternatives, observability and two additional follow-up answers. Company tracks remain recommendations, not verified historical questions.
