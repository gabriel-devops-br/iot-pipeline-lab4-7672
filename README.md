# IoT Pipeline Lab 4 — 7672

Projeto educacional de simulação de um pipeline IoT com mensageria, processamento de eventos e API REST.

## Tecnologias

- Python e Flask
- RabbitMQ
- PostgreSQL
- Docker e Docker Compose
- Gunicorn

## Arquitetura

1. O produtor gera eventos IoT.
2. O RabbitMQ distribui as mensagens.
3. O consumidor valida e processa os eventos.
4. O PostgreSQL registra os eventos.
5. Eventos duplicados são identificados.
6. Eventos inválidos são encaminhados para uma DLQ.
7. Uma API REST disponibiliza o resumo.

## Resultados

| Indicador | Resultado |
|---|---:|
| Eventos recebidos | 4 |
| Processados | 2 |
| Duplicados | 1 |
| Inválidos | 1 |

## API

- GET /health
- GET /summary

Device ID: `iot-device-7672`

Projeto desenvolvido para fins educacionais.

## API publicada no Render

- Health: https://iot-pipeline-lab4-7672.onrender.com/health
- Summary: https://iot-pipeline-lab4-7672.onrender.com/summary

## Validacao final

- 4 eventos recebidos
- 2 eventos processados
- 1 evento duplicado ignorado
- 1 evento invalido isolado na DLQ
- Teste de reproducibilidade em ambiente isolado concluido
