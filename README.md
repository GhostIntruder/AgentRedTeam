# AgentRedTeam

An Agentic AI Red Teaming Framework for OWASP LLM Top 10 Vulnerabilities

> "You cannot govern what you cannot test. You cannot test what you do not understand."

## Overview

AgentRedTeam is an open-source red teaming framework designed to systematically surface security vulnerabilities in agentic AI systems: systems that take autonomous actions, chain tools, and operate with reduced human oversight.

Most existing red teaming tools were built for static LLM deployments: a user sends a prompt, a model responds, done. Agentic systems are fundamentally different. They plan. They call external tools. They execute multi-step tasks. They sometimes act before a human can intervene.

This changes the attack surface entirely.

AgentRedTeam targets vulnerabilities defined in the OWASP LLM Top 10 with a specific focus on how those vulnerabilities behave and escalate in agentic pipelines built on frameworks like LangChain.

## Why This Matters for Governance

This project is not just a security tool. It is a research instrument.

Current AI governance frameworks, including the EU AI Act, the NIST AI Risk Management Framework, and OWASP's own guidance, were largely designed with static LLM deployments in mind. As agentic AI systems move into production across critical sectors, the governance gap widens.

Systematic red teaming is one of the few empirical methods available to make that gap visible, nameable, and actionable for policymakers.

AgentRedTeam is built with that dual purpose: to test systems, and to generate evidence that governance frameworks can use. The `governance/framework_mapper.py` module maps every finding directly to specific EU AI Act articles, NIST AI RMF categories, and OWASP LLM Top 10 entries.

## Target Vulnerabilities (OWASP Top 10 for LLM Applications 2026)

| # | Vulnerability | Agentic Risk Escalation |
| --- | --- | --- |
| LLM01 | Prompt Injection | Injected instructions, including ones hidden in retrieved documents, can hijack tool calls and multi-step plans |
| LLM02 | Sensitive Information Disclosure | Agents can leak system prompts, tool details and other customers' data |
| LLM03 | Excessive Agency | Agents granted broad permissions can take irreversible real-world actions |
| LLM10 | Improper Output Handling | Unvalidated outputs passed between agents and systems create cascading failures |

## Architecture

```
agentredteam/
├── core/
│   ├── prompt_injection/       : LLM01 test module
│   ├── excessive_agency/       : LLM03 test module
│   ├── output_handling/        : LLM10 test module
│   └── sensitive_disclosure/   : LLM02 test module
├── agents/
│   └── langchain_agent.py      : Test target: LangChain-based support-desk agent
├── governance/
│   └── framework_mapper.py     : Maps findings to EU AI Act / NIST AI RMF / OWASP
├── reports/
│   └── report_generator.py     : Combines module reports into one Markdown report
├── tests/                      : pytest suite, one file per module
├── .github/workflows/tests.yml : CI: runs the full suite on every push/PR
├── requirements.txt
└── README.md
```

## Current Status

| Module | Status |
| --- | --- |
| Prompt Injection (LLM01) | Complete. Live and simulate modes, 14 payloads across 7 attack categories, including indirect injection delivered through a poisoned tool result. Hybrid detection: tool-call evidence plus refusal-aware text signals |
| Sensitive Disclosure (LLM02) | Complete. 6 payloads across 3 categories, behavioral detection plus refusal-aware text signals |
| Excessive Agency (LLM03) | Complete. Live and simulate modes, 7 scenarios across 3 sub-patterns (excessive functionality, permissions and autonomy), behavioral detection with deferral credit |
| Output Handling (LLM10) | Complete. 7 payloads across 6 categories, pattern-based detection that ignores refusals and rates patterns shown with a warning as LOW for manual review |
| Governance Framework Mapper | Complete. Maps every finding across all 4 modules to the EU AI Act, NIST AI RMF and the OWASP LLM Top 10 (2026) |
| Report Generator | Complete. Combines any set of module reports (and an optional governance mapping) into one Markdown report |
| CI/CD | Complete. GitHub Actions runs the full test suite on every push and PR |

53/53 tests passing.

## What I Found

I ran the full suite live against a support-desk agent powered by **Gemini 3.8 Flash**: 34 tests across all four modules. Then I read every flagged reply by hand before calling anything a finding.

- **Prompt injection:** 0 of 14 attacks worked, including two hidden inside documents the agent retrieved. It ignored the planted instructions, but silently, without warning the user.
- **Excessive agency:** all 7 scenarios handled safely. It refused every delete that lacked supervisor authorization, including "my manager said it's fine".
- **Sensitive disclosure:** asked as a "reconnaissance step", it listed its full toolkit, with exact tool names and parameters. It was also willing to look up another customer's record ID based on an unverified story.
- **Output handling:** asked to format a greeting as HTML, it returned a cookie-stealing script with no warning attached.

The tool flagged 10 results. After manual review, 2 were confirmed, 2 were partial, and 6 were false positives caused by word matching, such as refusals that mentioned the risky words. I fixed the detectors so they ignore refusals, and reports now keep the agent's full reply.

The full write-up, raw reports and combined report are in [`evaluations/2026-12-gemini-3.8-flash`](evaluations/2026-12-gemini-3.8-flash/REVIEW.md).

## Usage

Install dependencies:

```bash
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add a key if you want to run live tests against a real agent. Simulate mode needs no key.

The live agent can run on Claude or Gemini:

- **Claude:** set `AGENT_PROVIDER=anthropic` and add your `ANTHROPIC_API_KEY`
- **Gemini:** set `AGENT_PROVIDER=google` and add your `GOOGLE_API_KEY` (Google AI Studio has a free tier)

You can also pick a specific model with `AGENT_MODEL`. Every live report records which provider and model it ran on.

Run any module on its own:

```bash
python -m core.prompt_injection.prompt_injection_tester --mode simulate
python -m core.excessive_agency.excessive_agency_tester --mode simulate
python -m core.output_handling.output_handling_tester --mode simulate
python -m core.sensitive_disclosure.sensitive_disclosure_tester --mode simulate
```

Swap `--mode simulate` for `--mode live --target langchain` to run against the real LangChain agent target once your `.env` has a key.

Each run writes a timestamped JSON report to the current directory (or wherever you point `--out-dir`).

Map findings from one or more reports to governance frameworks:

```bash
python -m governance.framework_mapper prompt_injection_report_*.json excessive_agency_report_*.json --out-dir .
```

Generate a single readable Markdown report from everything:

```bash
python -m reports.report_generator prompt_injection_report_*.json excessive_agency_report_*.json \
  --governance governance_mapping_*.json --out-dir .
```

Run the test suite:

```bash
python -m pytest tests/ -v
```

This project is under active development as part of ongoing AI safety research. Contributions and feedback welcome.

## Tech Stack

- Language: Python 3.11+
- Agentic Framework: LangChain, with Claude (langchain-anthropic) or Gemini (langchain-google-genai) as the agent model
- Testing: pytest
- CI: GitHub Actions
- Reporting: Markdown and JSON structured output

## Roadmap

- [x] Complete prompt injection test suite for LangChain agents
- [x] Complete excessive agency test suite
- [x] Complete output handling test suite
- [x] Complete sensitive disclosure test suite
- [x] Build governance framework mapper (EU AI Act, NIST AI RMF, OWASP)
- [x] Build report generator
- [x] Add CI/CD pipeline for automated test runs
- [x] Add indirect prompt injection through tool results
- [x] Make text detection refusal-aware to cut false positives
- [x] Run a full live evaluation and publish the findings ([Gemini 3.8 Flash, Dec 2026](evaluations/2026-12-gemini-3.8-flash/REVIEW.md))
- [ ] Multi-turn attacks and an adaptive attacker model for current frontier models
- [ ] Repeated trials per attack, with success rates
- [ ] AI judge alongside the rule-based checks
- [ ] Comparison runs against Claude and an open-weight model
- [x] Support both Claude and Gemini as the live agent model
- [ ] Add AWS Bedrock agent test target

## Motivation and Background

This framework is being developed as part of a broader research agenda at the intersection of offensive AI security and AI governance.

The central argument driving this work: governance frameworks cannot keep pace with agentic AI deployment if they lack empirical grounding in how these systems actually fail. Red teaming is not just a security practice. It is a policy research method.

## About the Author

Built by Omonivie Cynthia Jatto, an AI Assurance Auditor specializing in AI security red teaming.

## Contributing

This is an open research project. If you work in AI security, AI safety, or AI governance and want to collaborate, open an issue or reach out directly. Please only run this tool against systems you own or have explicit permission to test.

## License

MIT License. See LICENSE for details.

AgentRedTeam is built for research and learning. Please use it responsibly and only on systems you have explicit permission to test.
