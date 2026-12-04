@echo off
rem Демонстрация: ассемблирование и исполнение тестовой задачи
if not exist out mkdir out
python -m src.assembler examples\vector_task_1.csv out\vector.bin --test
python -m src.interpreter out\vector.bin out\dump.json 100-205
type out\dump.json
