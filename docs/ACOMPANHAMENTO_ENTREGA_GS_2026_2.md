# Acompanhamento da entrega — FisioMAPA GS 2026.2

Este documento reúne apenas os controles necessários à entrega acadêmica. Resultados e procedimentos estão no [README](../README.md), em [resultados e metodologia](RESULTADOS_E_METODOLOGIA.md), em [execução e reprodução](EXECUCAO_E_REPRODUCAO.md) e em [testes e evidências](TESTES_E_EVIDENCIAS.md). O histórico de desenvolvimento, revisões e auditorias intermediárias permanece no Git, não em relatórios repetidos.

## Situação do código e da documentação

- Correções técnicas/documentais dos lotes A/B/C, testes isolados do IBGE e métricas de 16/11 consolidados no commit `1a49dd2` e integrados pelo [PR #6](https://github.com/EdeSufiatti/gs-2026.2-FisioMAPA/pull/6), merge `1ae4f06`.
- Explicação e sete evidências visuais da dashboard restauradas no commit `4dae0bb`, integrado pelo [PR #7](https://github.com/EdeSufiatti/gs-2026.2-FisioMAPA/pull/7), merge `570bf91`.
- Homologação histórica de 15/11: 19 verificações API/UI com Oracle FIAP, conforme [resultados.json](../assets/evidencias_dashboard/resultados.json).
- Validação local de 17/11: 577 testes Python e 715 subtestes aprovados separadamente; 32 testes HTTP Node; TypeScript/build Vite aprovados e nove cenários Edge/CDP com API simulada. [Evidência Python final](../assets/evidencias_revisao_final/VALIDACAO_PYTHON_BC_IBGE_2026-11-17_172725_BRT.txt). Não constitui homologação em nuvem ou validação clínica.

## Entregáveis acadêmicos a confirmar

| Item | Situação confirmada pelo repositório |
|---|---|
| Equipe | Cinco integrantes e RMs identificados no README; conferir dados na plataforma |
| PDF acadêmico único | Artefato final ou link não identificado no repositório analisado |
| Vídeo demonstrativo, até cinco minutos | Link final ainda não identificado; confirmar conteúdo e acessibilidade |
| Participação na competição | Intenção “QUERO CONCORRER” declarada no README; conferir os procedimentos oficiais e a frase no vídeo |
| Acesso à tutoria | Acesso efetivamente concedido e aceito não comprovado neste documento |
| Prazo, modelo e requisitos formais | Confirmar na plataforma FIAP e no enunciado oficial; as datas históricas não são substituto da regra vigente |
| Demonstração pública/AWS | Não homologada; a execução local está documentada, e AWS permanece evolução futura |

## Conteúdo esperado no PDF e demonstração

Conforme os requisitos acadêmicos historicamente registrados no projeto, conferir com o enunciado oficial: problema e público-alvo, objetivos, justificativa e tecnologias, fonte e tratamento de dados reais, funcionamento da POC, EDA, resultados e limites de IA, testes e evidências visuais, ODS e proposta verificável de avaliação de impacto, contribuições da equipe e links válidos. A efetiva entrega e os requisitos da competição são controlados pela plataforma FIAP.

## Limites da rastreabilidade

Dados SIA/SUS representam procedimentos aprovados, não pacientes ou demanda clínica; ausências não equivalem a zeros. A cobertura de agosto/2026 não foi certificada. A origem de métricas e as limitações de artefatos operacionais estão em [resultados e metodologia](RESULTADOS_E_METODOLOGIA.md#proveniência-das-métricas). O histórico de versões e os relatórios removidos nesta limpeza podem ser consultados em commits anteriores do Git.
