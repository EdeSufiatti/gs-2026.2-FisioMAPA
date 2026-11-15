# Acompanhamento interno da entrega — FisioMAPA GS 2026.2

Referência: 14/11/2026. Documento criado no DOC-03 para reunir os controles administrativos antes presentes na seção 16 do README. Preserva as pendências registradas no [DOC-02](RELATORIO_DOC_02.md), sem sobrescrever relatórios históricos nem declarar conclusão de atividades.

Este acompanhamento utiliza o enunciado CitizenTech fornecido integralmente pela responsável. Não substitui a plataforma FIAP nem comprova acesso remoto, publicação ou homologação integrada. A apresentação acadêmica, os resultados e as instruções estão no [README oficial](../README.md).

## 1. Identificação acadêmica e composição

- Preencher na abertura do README os nomes completos e RMs confirmados, sem presumir integrantes.
- A composição anteriormente registrada identifica dois integrantes. O enunciado exige **3 a 5**, salvo eventual exceção formal a comprovar. Os cinco espaços reservados no README não representam cinco participantes reais.
- Conferir a turma na capa do PDF e sua consistência com o README.
- Manter a distribuição de trabalho no [contrato existente](../config/contrato.md), sem duplicar tabela de responsabilidades.
- A implementação, os testes integrados e a documentação da dashboard permanecem com a frente responsável.

## 2. Requisitos e situação documental

O enunciado foi fornecido integralmente pela responsável durante a revisão; os exemplos tecnológicos não tornam todas as funcionalidades obrigatórias.

| Exigência | Situação documental |
|---|---|
| Problema real, público, objetivo e escolhas técnicas | Descritos no README; validação com gestores é evolução futura |
| Dados, tratamento, resultados e limites | Seções 4–7 do README, notebooks, manifesto e auditorias |
| Protótipo demonstrável e testes | Componentes e evidências locais presentes; homologação integrada depende da frente da dashboard |
| Pelo menos um ODS e proposta de medir impacto | ODS 3 e 10, seção 16.1 do README; nenhum resultado de impacto inventado |
| Equipe de 3–5 e identificação acadêmica | Composição final/RMs e eventual exceção ainda pendentes |
| Estrutura/readmes conforme template | [FIAP-PORTFOLIO-AI](https://github.com/fiap-tutoria/FIAP-PORTFOLIO-AI) indicado no enunciado; confronto integral com template externo pendente |
| Repositório privado e acesso da tutoria | Confirmar URL canônica, visibilidade e acesso aceito de `fiap-tutoria`; verificação de permissões pendente |
| PDF acadêmico único | **Pendente:** capa com nomes/turma; Introdução, Desenvolvimento, Resultados Obtidos ou Esperados e Conclusões |
| Conteúdo do PDF | Problema/público/tecnologias, origem/tratamento, códigos principais em texto legível, testes, visuais, ODS e método de impacto |
| Vídeo obrigatório de até cinco minutos | **Pendente:** link acessível; YouTube não listado se usado; “QUERO CONCORRER” somente para candidatura ao pódio |
| Todos os links no PDF | Incluir vídeo e repositório e conferir acesso; ZIP e capturas de código não substituem documentação |
| Prazo e congelamento | Confirmar prazo oficial na plataforma; nenhuma alteração após a data-limite |

## 3. Artefatos e referências de entrega

| Referência de entrega | Estado |
|---|---|
| Repositório de referência | [EdeSufiatti/gs-2026.2-FisioMAPA](https://github.com/EdeSufiatti/gs-2026.2-FisioMAPA) — confirmar URL canônica e acesso; há referências históricas a outro nome de repositório |
| Integração documentada | [PR #1](https://github.com/EdeSufiatti/gs-2026.2-FisioMAPA/pull/1) — merge local 93b4e22 confirmado; acesso remoto não conferido |
| PDF único | **[Inserir caminho/link após produção e revisão]** |
| Vídeo | **[Inserir URL após publicação e conferência]** |
| Demonstração web | **[Aguardar URL e evidências da frente responsável — seção 8.3 do README]** |
| Relatório da consolidação documental | [RELATORIO_DOC_01.md](RELATORIO_DOC_01.md) |

Os marcos de 17/11 (código), 18/11 (documentação/vídeo) e 19/11 (entrega) constam do histórico interno; a confirmação do prazo é na plataforma FIAP.

## 4. Pendências técnicas com efeito na entrega

| Pendência preservada | Referência | Condição para fechamento |
|---|---|---|
| Dashboard: funcionalidades, testes integrados, capturas e demonstração | Seções 8.1–8.3 do [README](../README.md#8-dashboard-e-evidências-da-interface) | Receber evidências reais da frente responsável, com ambiente/versão, e conferir consistência com a aplicação; condição para aprovação do README definitivo |
| Reprodução do CSV em clone limpo — CRLF/LF | [Auditoria da pipeline](AUDITORIA_PIPELINE_GS_2026_2.md) e seção 6.2 do README | Definir solução autorizada que preserve valores, proveniência e verificações de identidade |
| Conciliação CSV/Oracle | [Contrato de interpretação](CONTRATO_DADOS_E_INTERPRETACAO.md) e auditorias | Evidenciar a origem das diferenças antes de propor qualquer saneamento |
| Publicação coerente de previsões e índice | [Auditoria da pipeline](AUDITORIA_PIPELINE_GS_2026_2.md) | Implementar e validar, em lote próprio autorizado, o contrato de publicação por rodada e o consumo consistente |
| Pesos/scalers e interação dos widgets acadêmicos | Seções 5.4 e 10 do README | Identificar artefatos e validar reabertura separadamente; resultados históricos continuam preservados |

As verificações do DOC-03 são documentais e estáticas. Não fecham essas pendências, não revalidam experimentos e não autorizam alterações de dados, banco, modelos ou aplicação.

## 5. Registro e atualização

Registrar aqui as confirmações futuras com data e evidência correspondente. O vídeo, o PDF e a URL de demonstração continuam sem links validados. A URL canônica do repositório, sua visibilidade privada e o acesso aceito da tutoria ainda precisam de conferência. Os relatórios [DOC-01](RELATORIO_DOC_01.md), [DOC-02](RELATORIO_DOC_02.md) e [auditoria](AUDITORIA_PIPELINE_GS_2026_2.md) permanecem como registros dos respectivos fechamentos.
