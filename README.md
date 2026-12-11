# Solana AI Paper Trader — MVP para Render

Este pacote é um **MVP de monitoramento e simulação (paper trading)**. Não envia ordens, não assina transações e não acessa sua conta Coinbase ou carteira Solana.

## Funcionalidades
- Painel web FastAPI.
- Cotações públicas BTC-USD, ETH-USD e SOL-USD da Coinbase Exchange.
- Indicador didático de média móvel, sem recomendação de investimento.
- API `/api/market`, `/api/poll` e `/health`.
- Configuração de deploy para Render (`render.yaml`).

## Publicar no Render
1. Extraia o ZIP.
2. Crie um repositório GitHub vazio e envie **o conteúdo da pasta** para ele (não apenas o ZIP).
3. No Render, escolha **New + → Blueprint** ou **New + → Web Service**, conecte o GitHub e selecione o repositório.
4. Se usar Blueprint, o Render lerá `render.yaml`. Se usar Web Service, selecione Docker como runtime e `Dockerfile` como caminho.
5. Escolha o plano Free e faça o deploy.
6. Quando concluir, abra a URL `.onrender.com`; o painel deve aparecer.

## Limitações do plano gratuito
- O serviço gratuito pode entrar em suspensão após inatividade e levar algum tempo para acordar.
- O sistema não é um servidor garantido 24/7.
- O armazenamento local é efêmero: o histórico SQLite pode ser perdido em reinícios/redeploys. Não use como registro financeiro permanente.

## Rodar localmente
```bash
docker compose up -d --build
```
Abra `http://localhost:8000`.

## Segurança e escopo
- Este MVP apenas consulta dados públicos e mostra sinais ilustrativos.
- Não integra execução de ordens, Coinbase Advanced Trade autenticada, GMGN swaps ou Solana Agent Kit com carteira.
- Não há estratégia validada nem promessa de lucro.
- Não coloque senha, seed phrase, chave privada ou API secret no projeto ou no chat.
