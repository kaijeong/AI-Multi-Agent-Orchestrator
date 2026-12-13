# Contributing

Contributions, bug reports and reproducible test cases are welcome.

1. Open an issue describing the problem and a small testable proposal.
2. Fork the repository and create a topic branch.
3. Add a regression test for any defect before changing the implementation when practical.
4. Run `python -m unittest discover -s tests -v` and `python demo.py`.
5. Open a pull request with the change, actual test output, limitations and any new dependencies or permissions.

Keep changes narrow and preserve existing safety tests. Prefer the Python standard library for the initial core. Do not add credentials, personal data, confidential code, proprietary datasets, or paid-provider calls to tests. Clearly label mock results and unverified assumptions. AI-assisted contributions are welcome when reviewed and reproducible; contributors remain responsible for correctness and licensing.

For security issues, avoid posting exploitable details or secrets in public issues. Contact the maintainer via an available private channel if possible. A formal vulnerability disclosure process is a future task.

By submitting a contribution, you agree to license it under the project's MIT License and confirm that you have the right to contribute it.
