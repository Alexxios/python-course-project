### Security checks

**Static analysis**

| Scanner | Status | Error | Warning | Note | None | Unknown | HTML report |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| Bandit | Passed | 0 | 0 | 0 | 0 | 0 | [HTML](static.html) |
| Semgrep | Passed | 0 | 0 | 0 | 0 | 0 | [HTML](static.html) |

**OWASP ZAP**

| Scan identity | Status | High | Medium | Low | Informational | Unknown | HTML report |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| anonymous | Passed | 0 | 0 | 1 | 3 | 0 | [HTML](zap/anonymous.html) |
| student | Passed | 0 | 0 | 1 | 3 | 0 | [HTML](zap/student.html) |
| admin | Passed | 0 | 0 | 1 | 3 | 0 | [HTML](zap/admin.html) |

Static counts use SARIF levels (Bandit High/Medium/Low become Error/Warning/Note). Both static rows link to the shared HTML report.
ZAP counts alert groups, not affected URLs. Status follows each scan's exit code and the configured policy; permitted findings remain in the counts. **—** means results are unavailable or the scan was skipped.

Static pipeline: **Passed** · HTTPS/ZAP pipeline: **Passed**. [CI run](https://github.com/Alexxios/python-course-project/actions/runs/48740719242)
