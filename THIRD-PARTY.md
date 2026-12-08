# Third-party materials

The publication ZIP ships source, package manifests and recorded evidence. It excludes installed dependencies, bundled frontend output, model weights and external dataset records. The [MIT license](LICENSE) applies to project-owned code. Third-party materials retain their own terms.

The installed frontend tree reports MIT, ISC, BSD-3-Clause, Apache-2.0 and CC-BY-4.0 in package metadata. The lockfile also records platform-specific dependency variants. The source ZIP installs dependencies through the npm lockfile. If distributing dependencies or a built bundle, review the exact distributed components and retain their applicable copyright, license and attribution notices. Observe the BSD non-endorsement clause where applicable. For Apache-2.0 components, include the license, preserve applicable notices, carry forward NOTICE content where required and mark modified files. The installed `caniuse-lite` package declares CC-BY-4.0. If its data is redistributed, retain applicable credit and license information and indicate changes. Playwright and Chrome are optional validation tools obtained separately.

The benchmark invokes Qwen through a separately acquired local Ollama installation. Model outputs are archived as experimental evidence. The archive does not ship Ollama, model weights or third-party dataset records.

Sources · [OSI MIT text](https://opensource.org/license/mit) · [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
