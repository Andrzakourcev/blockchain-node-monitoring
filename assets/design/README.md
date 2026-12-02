# Исходники и изображения диаграмм ЛР 3

Все модели являются проектной документацией. SVG-файлы готовы для просмотра в браузере и GitHub. Исходники не являются кодом реализации системы.

| Изображение | Исходник | Нотация |
|---|---|---|
| c1-context.svg | c1-context.dot | C4 C1 |
| c2-containers.svg | draw_c4.py | C4 C2 |
| c3-collector.svg | draw_c4.py | C4 C3 |
| sequence-deployment.svg | draw_sequence.py | UML Sequence |
| sequence-collection.svg | draw_sequence.py | UML Sequence |
| sequence-alerting.svg | draw_sequence.py | UML Sequence |
| dfd-level1.svg | draw_dfd.py | DFD Level 1 |
| as-is.svg | as-is.bpmn, draw_bpmn.py | BPMN AS-IS |
| to-be.svg | to-be.bpmn, draw_bpmn.py | BPMN TO-BE |

Для повторной генерации выполните из этой папки (требуются Graphviz для C1, Python 3 и шрифт DejaVu Sans):

```bash
dot -Tsvg c1-context.dot -o c1-context.svg
python3 draw_c4.py
python3 draw_sequence.py
python3 draw_dfd.py
python3 draw_bpmn.py
```

BPMN-файлы содержат XML-модель и координаты BPMN DI; условия и таймеры заданы для проектного описания, не для выполнения процессным движком. SVG и BPMN генерируются из одной логической модели. Импорт в конкретном BPMN-редакторе не проверялся. C4, UML и DFD представлены редактируемыми текстовыми генераторами; они не являются XMI-моделями. Подробные пояснения и трассировка требований приведены в [отчёте](../../docs/design/report.md).
