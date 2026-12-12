# Статический анализ и тесты

Ревизия `local` · Python 3.12.15 · 2026-12-12 15:57:36 UTC

## 1. Black

```text
$ black --check --diff src tests vulture_whitelist.py
All done! ✨ 🍰 ✨
20 files would be left unchanged.

```

Код возврата — **0**

## 2. Flake8

```text
$ flake8 src --extend-ignore=CCR001

```

Код возврата — **0**

## 3. Когнитивная сложность

```text
$ flake8 src --select=CCR001 --max-cognitive-complexity=7

```

Код возврата — **0**

## 4. Pyrefly

```text
$ pyrefly check
 INFO Checking project configured at `pyrefly.toml`
 INFO 0 errors

```

Код возврата — **0**

## 5. Vulture · src

```text
$ vulture src vulture_whitelist.py

```

Код возврата — **0**

## 5а. Vulture · src и tests

```text
$ vulture src tests

```

Код возврата — **0**

## 6. Bandit · src

```text
$ bandit -r src
[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: None
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: None
[main]	INFO	running on Python 3.12.15
Run started:2026-12-12 15:57:37.101722+00:00

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 488
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 0

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
Files skipped (0):

```

Код возврата — **0**

## 6а. Bandit · tests

```text
$ bandit -r tests -c bandit-tests.yaml
[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: None
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: None
[main]	INFO	using config: bandit-tests.yaml
[main]	INFO	running on Python 3.12.15
Run started:2026-12-12 15:57:37.203667+00:00

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 1336
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 2

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
Files skipped (0):

```

Код возврата — **0**

## 7. Pytest

```text
$ python -m pytest -q
........................................................................ [ 74%]
.........................                                                [100%]
97 passed in 5.65s

```

Код возврата — **0**
