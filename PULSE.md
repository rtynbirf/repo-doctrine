# ПУЛЬС

Живой журнал здоровья репозитория. ПУЛЬС-протокол v2 (PID1): воркфлоу «ПУЛЬС v2» (.github/workflows/self-audit.yml) еженедельно обследует репозиторий и пишет сюда.
Источник истины — состояние репозитория в момент замера (журнал-из-фактов). Ритм без шума: коммит делается только при существенном изменении показаний; строка даты на ритм не влияет.

| Замер | Значение |
|---|---|
| Дата замера (UTC) | 2026-12-07 19:02 |
| Ветка | main |
| Содержательных коммитов (без пульсовых) | 549 |
| Файлов в индексе (без PULSE.md) | 143 |
| Техдолг (TODO/FIXME, строк, без PULSE.md) | 31 |
| Первый коммит | 2026-10-31 |
| Последний содержательный коммит | 2026-12-07 |

## Пульс-оценка

Детерминированная, без ручных суждений: гигиена 9×10 очков + свежесть содержательного коммита (≤14 дн = 10, ≤30 дн = 5, дольше = 0). Техдолг фиксируется, но не штрафуется — честная работа в процессе не наказывается.

| Компонент | Очки |
|---|---|
| Гигиена (9 из 9) | 90 / 90 |
| Свежесть (0 дн., содержательный: 2026-12-07) | 10 / 10 |
| **Итого** | **100 / 100** |

## Гигиенический стек

| Компонент | Статус |
|---|---|
| README | ✓ |
| LICENSE | ✓ |
| .gitignore | ✓ |
| SECURITY.md | ✓ |
| CONTRIBUTING.md | ✓ |
| CODEOWNERS | ✓ |
| AGENTS.md | ✓ |
| dependabot.yml | ✓ |
| CI-воркфлоу | ✓ |

## ТРЕВОГА: техдолг вырос

TODO/FIXME: 20 → 31 строк (+11). Причина роста — см. свежие коммиты. Замер не исправляет код, он кричит.

## Как это работает

- Каждый понедельник 04:17 UTC воркфлоу заново измеряет репозиторий; коммит — только если показания изменились по существу (ритм без шума).
- История PULSE.md = кардиограмма без шума: каждый коммит здесь — реальное событие.
- Режим «только-добавление»: не трогает ни код, ни чужие файлы; пин зависимости по SHA; машиночитаемый блок внизу — для агентов и корневого ПУЛЬС-1.

```json
{"pulse_version": 2, "score": 100, "hygiene": 9, "fresh_days": 0, "debt": 31, "commits": 549, "files": 143, "branch": "main"}
```


## T17 manifest producer repair · 2026-12-08
- PR: https://github.com/rtynbirf/repo-doctrine/pull/78
- `wave6-t17-manifest-freshness` run `47955851317` on head `eb2888ce217b4cac2b69783d2435f51271a380ab`: SUCCESS; canonical `make manifest`, `make manifest-check`, manifest tests and disarm all completed.
- The workflow produced manifest-only commit `668d7c7c3401433a24f1e4f7303e80545a810295`; `PULSE.md` is an excluded living file, so this status note does not invalidate the generated manifest.
- Current branch head is checked separately; do not mark PR merged or alarm #77 resolved until required checks on the latest head and the post-merge push-run are green.
