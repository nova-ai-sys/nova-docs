# Changelog

## 1.0.0-beta.1 (2026-12-14)


### ⚠ BREAKING CHANGES

* restructure the docs as a standalone, published repository

### Features

* **a2a:** A2A orchestrator — planner, executor, budgets and live run diagrams ([#15](https://github.com/nova-ai-sys/nova-docs/issues/15)) ([0d729e8](https://github.com/nova-ai-sys/nova-docs/commit/0d729e8a8fe6885ee7d3ff0a94a38498c9ce5e84))
* add MCP server, Streamlit UI, tool modules, and full documentation ([935d173](https://github.com/nova-ai-sys/nova-docs/commit/935d173b47219321bcef15cdfbc42883fb09ef2a))
* auth system (Cognito), user profiles, API keys, and GPU scaling ([ac5a309](https://github.com/nova-ai-sys/nova-docs/commit/ac5a3090da1fbd652e3e66aa55b5b4183eaf4dc1))
* auto-inject knowledge base context into agent turns ([70b12d1](https://github.com/nova-ai-sys/nova-docs/commit/70b12d10bec1016ad9e02f99a1cc13f51bf07abd))
* changed to new rebrand ([#17](https://github.com/nova-ai-sys/nova-docs/issues/17)) ([9ae9aab](https://github.com/nova-ai-sys/nova-docs/commit/9ae9aab72c23624ff37c82e7dede6c06fc7f1a14))
* **k8s:** add AWS EKS deployment with CI/CD pipeline ([d3c7e2e](https://github.com/nova-ai-sys/nova-docs/commit/d3c7e2eee3380995263bf2da3b15d24ca6bc3be1))
* **mcp-connections:** added connections to Google, Microsoft and GitHub per user, improved provider selector and overall visibility of the application ([#13](https://github.com/nova-ai-sys/nova-docs/issues/13)) ([e5e0c20](https://github.com/nova-ai-sys/nova-docs/commit/e5e0c20377370428fadd9ccce6e91a42fc9bf04e))
* react UI, streaming, MCP client, runtime settings ([f02fab8](https://github.com/nova-ai-sys/nova-docs/commit/f02fab824fbcc5f859d3b74f243b4b958d160f05))
* restructure the docs as a standalone, published repository ([817b909](https://github.com/nova-ai-sys/nova-docs/commit/817b90968f24f7ac0d1211a0c69cbe92afebcff1))
* updated landing page and documentation ([7fe51d4](https://github.com/nova-ai-sys/nova-docs/commit/7fe51d4f4b71cb3c9fdd5338480563e2f2c42cb0))
* updated README.md ([8c5a7da](https://github.com/nova-ai-sys/nova-docs/commit/8c5a7daca0d044d76958f6527b20721451915c09))
* **US6:** intuitive scheduler form + comprehensive documentation for all capabilities ([fb546c5](https://github.com/nova-ai-sys/nova-docs/commit/fb546c56211b010eee221577f0ce7ab766ead4a9))


### Bug Fixes

* **k8s:** use actual ECR images and add imagePullPolicy Always ([03689b1](https://github.com/nova-ai-sys/nova-docs/commit/03689b1e7463d5c20f6e682ad960098034ec6a54))


### Documentation

* **a2a:** programs on the same computer need no token ([82fd076](https://github.com/nova-ai-sys/nova-docs/commit/82fd07639e9cdfcdeaf31d49103e80bdd670296b))
* add choosing a model and the configuration reference ([da6cce6](https://github.com/nova-ai-sys/nova-docs/commit/da6cce67970296ef790587ddc0cd13a219594f61))
* add what's new and the upgrade note ([4515853](https://github.com/nova-ai-sys/nova-docs/commit/4515853f1b5d5a7953054ede8db09e5d9d949bee))
* **api:** inbox, live events, run now, recheck, bulk document delete and new settings ([7d48b81](https://github.com/nova-ai-sys/nova-docs/commit/7d48b810cac47256ecd1caf1986d8a60526b6e0c))
* **brain:** remember and forget on request, grounded write-ups, stricter reviews ([7234257](https://github.com/nova-ai-sys/nova-docs/commit/7234257ca94cd1c6d5af18a89dae5d5d08963f20))
* **capabilities:** Gemini, automatic model choice, the beta's sign-in and the helpers ([43e3dab](https://github.com/nova-ai-sys/nova-docs/commit/43e3dabea5b382e3e0e5bd1979ef7184aa7a9864))
* code execution on Windows runs in subprocess mode with confirmation ([604cb0a](https://github.com/nova-ai-sys/nova-docs/commit/604cb0ac61e2072ee9bddb23daab3c02e78bfb80))
* **configuration:** choosing the model automatically ([ac57774](https://github.com/nova-ai-sys/nova-docs/commit/ac577749cb134deac01547ee3c2024fb6b68926e))
* **connections:** rewrite for sign-in with PKCE and the device flow ([0a1c3cd](https://github.com/nova-ai-sys/nova-docs/commit/0a1c3cd250d07e0c50e78b61e9c5a02574f6e41e))
* document data storage layout ([a62fad2](https://github.com/nova-ai-sys/nova-docs/commit/a62fad217aac3e1fffa7f105c2677029db6a94d4))
* document revocation on disconnect and A2A tokens ([0796b6c](https://github.com/nova-ai-sys/nova-docs/commit/0796b6c0dfd9d1ac15ee1e89e6de68e318963324))
* document secrets at rest and loopback-only defaults ([c8b3bc5](https://github.com/nova-ai-sys/nova-docs/commit/c8b3bc561b27459d619a09d6d37035129b94aa04))
* document the brain, memory across chats, projects, personalisation and reviews ([a4f0cba](https://github.com/nova-ai-sys/nova-docs/commit/a4f0cba75c3cad5019446939812c0ccb042b018f))
* document the macOS code sandbox and no default MCP server ([5ecdd4d](https://github.com/nova-ai-sys/nova-docs/commit/5ecdd4db96fd0dcc2266970bc2bf392c5458022f))
* helpers in the run diagram, plain-word steps, connections coming soon in the beta ([9077823](https://github.com/nova-ai-sys/nova-docs/commit/9077823bfeade51ee773f481ffa47ab0639b3b32))
* let the viewers theme the diagrams, drop hard-coded colours ([089a2d7](https://github.com/nova-ai-sys/nova-docs/commit/089a2d7f0f0d073e3638290a4c6ce41e7e278867))
* models are unloaded after five idle minutes ([643c2d0](https://github.com/nova-ai-sys/nova-docs/commit/643c2d0fae15322084ab9022c60b54e6ca15612c))
* NOVA 1.0 Beta ([3115084](https://github.com/nova-ai-sys/nova-docs/commit/31150847bd1950665d37746734b2f61d1370ab13))
* **projects:** browse Google Drive and import whole folders ([7325d07](https://github.com/nova-ai-sys/nova-docs/commit/7325d07be0be4c699b0530ce105dcd7d11205eaf))
* rewrite setup as a beginner guide and document the sandbox and make dev ([369dce8](https://github.com/nova-ai-sys/nova-docs/commit/369dce8aa9d9aaa2ffa0ab5cb5a96dbc55e04fb1))
* rewrite the readme and note the commit conventions ([92ea5f9](https://github.com/nova-ai-sys/nova-docs/commit/92ea5f98fc82da8c35799d86eb0b358d53edbd73))
* routines and the inbox, automatic model choice, reasoning and Gemini ([ab16ccd](https://github.com/nova-ai-sys/nova-docs/commit/ab16ccde2a0d17f606859d53c188894855f9db51))
* **scheduler:** note that a run missed during sleep is made up ([dfb9086](https://github.com/nova-ai-sys/nova-docs/commit/dfb908654aa1b4303b1bbab4c24095617738c76c))
* **scheduler:** rewrite automations for plain schedules, sentences and templates ([22f81b6](https://github.com/nova-ai-sys/nova-docs/commit/22f81b6199a4da8b9f0818a1d177574c8ce7b13f))
* **setup:** add Windows steps ([9b0d11e](https://github.com/nova-ai-sys/nova-docs/commit/9b0d11e7f860b5d4e51c19bccf19c3cb49f4f07f))
* **setup:** opt in to the LAN for phone access; Windows can run code natively ([3751f62](https://github.com/nova-ai-sys/nova-docs/commit/3751f628cdb4fdcebf432f9b080953e5b425a292))
* update existing pages for the brain, projects and the new sign-in ([da91df5](https://github.com/nova-ai-sys/nova-docs/commit/da91df515d6dbdec482b34e499d933c3f51a2984))
* what's new in NOVA 1.0 Beta, and the beta status up front ([5904328](https://github.com/nova-ai-sys/nova-docs/commit/59043286c6f4899303fc081fda0ad19747b1fc14))


### Miscellaneous

* point repo links to the nova-ai-sys organization ([a113214](https://github.com/nova-ai-sys/nova-docs/commit/a113214707a729413db11a86568e61fcfbc8f563))
* **release:** version the docs with the app, from 1.0 beta ([81388d4](https://github.com/nova-ai-sys/nova-docs/commit/81388d44fbc02c22153dd9f81bd99148ed5dbf5b))
* remove all Kubernetes/EKS infrastructure and manifests ([3d3d6cd](https://github.com/nova-ai-sys/nova-docs/commit/3d3d6cde476e0810066dc8f1bf8d01f1d95f7f50))
