---
author: Drew Breunig
created_at: '2026-01-27T13:45:11.781013'
id: ffda78be-6327-4897-8da5-75b815df7bb6
publish_date: '2026-01-08T00:00:00'
source_url: https://www.dbreunig.com/2026/01/08/a-software-library-with-no-code.html
title: A Software Library with No Code
topics:
- Language-Agnostic Libraries
- Testing Frameworks
- Code Generation Tools
- Specification-Driven Development.
updated_at: '2026-01-27T13:54:00.568117'
---

# Summary
The article introduces "whenwords", a software library that contains no code but instead provides specifications and tests for its functionality. The author explores the concept of a "software library without code" and discusses five reasons why traditional libraries with code are still necessary, including performance, testing, support, updates, and community.

# Key Points
- Whenwords is a language-agnostic library that supports multiple programming languages, including Ruby, Python, Rust, Elixir, Swift, PHP, and Bash.
- The library contains specifications (SPEC.md), tests (tests.yaml), and installation instructions (INSTALL.md) for building the library in various languages.
- Traditional libraries with code are still necessary due to performance, testing, support, updates, and community concerns.
- Performance is a significant concern, as well-defined standards can help tackle complex tasks quickly, but may require optimization for large-scale use cases.
- Testing becomes complicated when implementing spec-only libraries, especially in moderately complex projects.
- Providing support and bug fixes can be challenging with spec-only libraries due to inconsistent failures.
- Updates matter, especially for foundational libraries that rely on constant security patches and maintenance.
- Community and interoperability are crucial for spec-only libraries, as they provide a platform for users to contribute and fix bugs.
- The author acknowledges the limitations of their model but encourages exploration and discussion.

# Notes
The article highlights the importance of specifications and tests in ensuring the functionality of software libraries. Whenwords provides a unique approach by relying on specifications and testing rather than code implementation, making it accessible to developers who may not be familiar with coding. The author also emphasizes the need for performance optimization and community involvement when implementing spec-only libraries.
Some important details worth remembering include:
* Whenwords has 125 tests, which is significantly fewer than SQLite's 51,445 tests.
* The library relies on a well-defined standard (Unix time) to ensure compatibility across languages.
* Spec-only libraries may struggle with large-scale use cases due to performance concerns.
* Community involvement is essential for spec-only libraries, as it provides a platform for users to contribute and fix bugs.
* The author acknowledges the limitations of their model but encourages exploration and discussion.