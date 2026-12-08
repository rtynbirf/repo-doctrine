# NEXT_WAVE · repo-doctrine · передача 2026-12-08

## Текущее состояние и цель

Main на входе: 27452bf8a69fee0233959540867e125400f8aad3. PR #76 merged (merge commit 61e6a34204084c2e29ee0906df5b1107cc3beb40), но post-merge push-run 47949610264 открыл #77: wave6 push event пропустил rebuild step (он разрешён только для pull_request), а revo-obhod.yml вручную заменял SHA только для уже существующих строк. Это не покрывает новые/удалённые tracked paths и не является каноническим генератором.

**P0 — стабилизировать manifest producer до любого T24-тиража.**
- В .github/workflows/revo-obhod.yml после git add -A выполнять make manifest, затем make manifest-check, затем git add MANIFEST_SHA256.txt.
- Удалить ручную sed-подмену строк.
- wave6-t17-manifest-freshness оставить pre-merge PR gate + workflow_dispatch; убрать push trigger, который соревнуется с post-push автопилотом.
- Регрессия: tests/test_manifest_check_workflow.py проверяет порядок canonical make targets, отсутствие sed и отсутствие push-trigger у wave6.
- Приёмка: PR run make manifest + make manifest-check + tests зелёные; после merge push-run РЕВО сам пересобирает и проверяет manifest; #77 закрывается только зелёным фактом.

## Следующий инкремент: T24 pin-dozor pilot (P1)

Источник backlog: issue #70, 204 кандидата в 90 публичных репозиториях. Не выполнять массовую замену до одного пилота.

### Пилот
1. Выбрать один файл: rtynbirf/.github/.github/workflows/codeql.yml.
2. Для каждого action ref из выбранного файла получить полный 40-char commit SHA по каноническому GitHub tag/release и проверить commit endpoint; короткий 12-char prefix или HTTP 404 сам по себе не является доказательством неверного пина.
3. Сверить путь action, tag/version comment, commit SHA и доступность commit object двумя независимыми способами (GitHub API + refs/tags/commit endpoint).
4. Подготовить dry-run: old ref → resolved full SHA → evidence URL → verdict (VERIFIED / MISMATCH / UNRESOLVED). Никаких изменений в .github до полного dry-run и проверки потребителей.
5. Если пилот принят — отдельный PR только для .github, с CI, CodeQL и повторным pin scan.

### Зависимости и границы
- Доступ к публичным репозиториям через GitHub API; для приватных нужен отдельный разрешённый W3_PAT, в этой передаче он не используется.
- Не печатать/не сохранять токены; не менять чужие репозитории в рамках пилота.
- Не принимать 404 как доказательство без повторной пробы и проверки точного endpoint/ref.
- Не менять короткий SHA механически: сначала разрешить commit и сверить tag/version.
- Не закрывать #70 по одному зелёному пилоту; 204 кандидата требуют отдельного полного отчёта.

## Остальные хвосты
- #60: этапы 1–5 помечены выполненными в issue; этап 0 содержит ручной UI-переключатель уведомлений владельца. Агент не заявляет его выполненным.
- T25 / #34: проверить live issue/run; историческая ссылка в README не доказывает текущую приёмку.
- #75: закрывать только после P0 manifest repair, обновлённого roadmap/handoff, актуального зелёного CI и подтверждённого push-run.

## Acceptance record
На этой передаче PR ещё не создан. Точный PR/head/run ID добавляется после фактического создания и проверки.
