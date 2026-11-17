**FisioMAPA — Camada analítica de qualidade do CSV DATASUS**

> **Complemento de 14/11/2026, lote 2:** o relato abaixo conserva a entrega histórica desta camada. A EDA agora incorpora QD-01 e foi executada integralmente; houve nova leitura Oracle autorizada. Conciliação atual: 9.112 pares numericamente iguais, 1.342 positivos diferentes, 204 positivo CSV/zero Oracle, 3.634 ausência/zero e 72 exclusivos Oracle. Os 10.454 pares positivos de ambos os lados citados abaixo se dividem em 9.112 iguais + 1.342 diferentes; não eram prova de igualdade. Fonte, derivado, manifesto e script desta camada permanecem byte a byte preservados. Consulte o relatório vigente, seção K (registro histórico disponível no Git) para evidências, QD-01 e pendências semânticas.

Conferência e implementação em 14/11/2026, na branch `feature/auditoria-indice-fisiomapa`. Esta camada acrescenta sinalização e critérios reprodutíveis a uma fonte fixa. Não corrige valores da fonte, não integra os notebooks e não concilia o Oracle.

**Artefatos e reprodução**

| Arquivo novo | Finalidade |
| --- | --- |
| `scripts/qualidade_datasus_csv.py` | Validação e transformação independente, apenas biblioteca padrão Python |
| `tests/test_qualidade_datasus_csv.py` | Testes focados, sintéticos e sobre o CSV de referência |
| `data/qualidade_datasus/FisioMAPA_SIA_2023_09_a_2026_08_qualidade.csv` | As 14.292 observações originais e 17 colunas adicionais |
| `data/qualidade_datasus/manifesto_qualidade.json` | Hashes, esquema, regras, resultados por mês/município, comparações e seleção |
| `docs/qualidade_datasus_csv.md` | Interpretação técnica e pendências |

Da raiz do repositório:

```powershell
python -B -X utf8 scripts/qualidade_datasus_csv.py --validar-apenas
python -B -X utf8 -m unittest discover -s tests -p test_qualidade_datasus_csv.py -v
```

A geração inicial foi executada com `python -B -X utf8 scripts/qualidade_datasus_csv.py`. Para reproduzir os arquivos, é obrigatório escolher um diretório ainda inexistente:

```powershell
python -B -X utf8 scripts/qualidade_datasus_csv.py --saida data/qualidade_datasus_nova_execucao
```

Os caminhos relativos são resolvidos contra a raiz encontrada a partir de `__file__`, independentemente do diretório de execução. A fonte é fixa; a CLI não permite desativar a conferência do hash. Toda validação precede a criação das saídas. Diretório existente é recusado e os arquivos são abertos com criação exclusiva. A geração concluída é identificada pelo manifesto íntegro e pelo hash correspondente do derivado. Não há datas variáveis nem caminhos da máquina nos arquivos gerados. A reprodução exige a mesma fonte e os mesmos bytes do script, cujo hash também consta do manifesto.

O CSV derivado permanece local e está abrangido pela regra preexistente `*.csv` do `.gitignore`. Nenhum arquivo foi adicionado ao índice do Git e essa regra não foi alterada.

**Inventário e identidade da fonte — confirmado nesta execução**

Fonte: `data/eda/FisioMAPA_SIA_2023_09_a_2026_08_painel_longo.csv`.

SHA-256 esperado e encontrado:

```text
376126023ed39b8fd4f2d2b3d407660e0859e1177521bbac69bc8556c75113e1
```

| Característica | Resultado |
| --- | --- |
| Tamanho da fonte | 720.910 bytes |
| Registros | 14.292 |
| Municípios | 397 códigos IBGE de seis dígitos |
| Competências | 36, consecutivas, setembro/2023 a agosto/2026 |
| Subgrupo SIGTAP | `0302`, preservado como texto |
| Quantidades ausentes | 3.634 (25,4268%) |
| Quantidades positivas observadas | 10.658 |
| Zeros numéricos observados | 0 |
| Soma das quantidades disponíveis | 7.335.994; não corresponde a produção completa demonstrada |
| Chaves município/mês duplicadas | 0 |

A fonte possui as seis colunas `codigo_ibge6`, `municipio`, `mes_processamento`, `qtd_aprovada`, `subgrupo_sigtap` e `status_dado`. A grade é completa no sentido de conter 397 × 36 chaves, mas a variável de produção contém ausências. Existência da linha e disponibilidade do valor são propriedades distintas.

A conferência independente comunicada pela responsável identifica como antecedente `sia_cnv_qbpr172611177_12_157_238.csv`, extraído por **mês de processamento**, com recorte territorial declarado de residência. O script confirma a identidade do painel longo, não reabre o antecedente e não comprova o significado dos campos do extrator. Mês de processamento não deve ser tratado como mês de atendimento. O CSV de agosto isolado e `sia_cnv_qbpr235113177_85_73_46.csv`, apresentado por mês de atendimento, não substituem esta fonte.

**Validações e preservação**

Foram validados hash, tamanho, cabeçalho e largura das linhas; códigos textuais no formato PR de seis dígitos; meses canônicos e válidos; consistência do nome por código; subgrupo; quantidade inteira não negativa ou campo vazio; coerência entre quantidade e `status_dado`; unicidade das chaves; calendário e dimensões de referência. A validação do formato IBGE não equivale a uma consulta de validade cadastral externa.

Campo vazio exige `sem_valor_exibido_tabnet`; inteiro observado, inclusive zero, exige `observado`. Texto não numérico, fração, valor negativo e status incompatível interrompem a execução. Nenhuma inconsistência desse tipo foi encontrada na fonte de referência. Divergência de hash, dimensões ou critérios de seleção também bloqueia a geração.

As seis colunas originais, seus valores textuais e a ordem das linhas são conservados. Não há `fillna`, imputação, remoção, agregação nem criação de observações. A saída tem 23 colunas, separador `;`, UTF-8 e quebras LF: trata-se de uma nova serialização com colunas adicionais, não de uma cópia byte a byte do arquivo original.

O derivado gerado tem 3.818.347 bytes e SHA-256:

```text
bfc8deec8241f2736a6ef6b74752597de1aef894a16d44da3f55476bae557c60
```

O manifesto registra esse hash, o hash da fonte em cada linha do derivado e a versão `qualidade-datasus-csv-v1`, além das transformações. As proporções e percentuais derivados são apresentados com seis casas decimais, arredondamento HALF_UP e ponto decimal. Os limiares são avaliados antes do arredondamento.

**Significado das colunas acrescentadas**

| Coluna | Definição |
| --- | --- |
| `disponibilidade_valor` | `ausente`, `zero_observado` ou `positivo_observado`; não representa situação assistencial |
| `valor_disponivel` | `1` se a quantidade está preenchida, inclusive zero; `0` para campo vazio |
| `proporcao_ausencias_municipio` | Ausências do município / 36 competências da fonte |
| `proporcao_ausencias_mes` | Ausências no mês / 397 municípios da fonte |
| `mes_anterior_calendario` | Mês imediatamente anterior, incluindo virada de ano |
| `comparabilidade_mes_anterior` | `sem_registro_mes_anterior`, `valor_ausente_no_par`, `par_observado_base_zero` ou `par_observado_base_positiva` |
| `diferenca_absoluta_mes_anterior` | Quantidade atual menos a anterior, somente com ambos os valores observados |
| `variacao_percentual_mes_anterior` | 100 × (atual − anterior) / anterior, somente com base positiva; vazio quando indefinida |
| `mudanca_expressiva_50pct` | `queda` para redução ≥ 50%, `aumento` para aumento ≥ 50%, `nao` abaixo do limiar, `nao_avaliavel` sem percentual definido |
| `adequacao_temporal_modelagem` | Agosto: `pendente_verificacao_agosto_2026`; demais: `periodo_experimento_original_sem_garantia_completude` |
| `periodo_modelagem_original` | `1` em setembro/2023–julho/2026; `0` em agosto/2026 |
| `periodo_entrada_teste_principal` | `1` em fevereiro–abril/2026 |
| `periodo_alvo_teste_principal` | `1` em maio–julho/2026 |
| `janelas_historicas_ate_2026_04` | Número de janelas completas de seis meses terminando até abril/2026, repetido nas linhas do município |
| `janela_teste_completa` | Município com os seis valores de fevereiro–julho/2026 observados; flag `0`/`1` |
| `municipio_elegivel_experimento_principal` | Janela de teste completa e pelo menos oito janelas históricas; flag `0`/`1` |
| `fonte_sha256` | Identidade do CSV original validado |

As flags de período descrevem o calendário do protocolo. Não asseguram que cada registro tenha sido utilizado no ajuste da LSTM; elegibilidade municipal, disponibilidade do valor e participação efetiva são conceitos diferentes.

**Ausências por competência — confirmado**

O denominador é sempre 397. Os totais abaixo somam somente valores disponíveis e não permitem comparação direta como se a cobertura fosse constante.

| Mês | Ausências | Proporção | Valores observados | Soma disponível |
| --- | ---: | ---: | ---: | ---: |
| 2023-09 | 103 | 25,94% | 294 | 204.697 |
| 2023-10 | 84 | 21,16% | 313 | 209.973 |
| 2023-11 | 105 | 26,45% | 292 | 197.124 |
| 2023-12 | 90 | 22,67% | 307 | 183.425 |
| 2024-01 | 118 | 29,72% | 279 | 185.823 |
| 2024-02 | 122 | 30,73% | 275 | 190.312 |
| 2024-03 | 119 | 29,97% | 278 | 205.706 |
| 2024-04 | 111 | 27,96% | 286 | 211.154 |
| 2024-05 | 112 | 28,21% | 285 | 212.230 |
| 2024-06 | 111 | 27,96% | 286 | 209.134 |
| 2024-07 | 95 | 23,93% | 302 | 209.752 |
| 2024-08 | 102 | 25,69% | 295 | 218.482 |
| 2024-09 | 101 | 25,44% | 296 | 221.741 |
| 2024-10 | 90 | 22,67% | 307 | 217.388 |
| 2024-11 | 93 | 23,43% | 304 | 202.367 |
| 2024-12 | 111 | 27,96% | 286 | 168.194 |
| 2025-01 | 104 | 26,20% | 293 | 184.129 |
| 2025-02 | 104 | 26,20% | 293 | 196.246 |
| 2025-03 | 98 | 24,69% | 299 | 190.849 |
| 2025-04 | 94 | 23,68% | 303 | 203.742 |
| 2025-05 | 93 | 23,43% | 304 | 218.594 |
| 2025-06 | 93 | 23,43% | 304 | 215.318 |
| 2025-07 | 103 | 25,94% | 294 | 241.548 |
| 2025-08 | 101 | 25,44% | 296 | 235.929 |
| 2025-09 | 93 | 23,43% | 304 | 236.591 |
| 2025-10 | 99 | 24,94% | 298 | 236.509 |
| 2025-11 | 85 | 21,41% | 312 | 218.694 |
| 2025-12 | 115 | 28,97% | 282 | 196.833 |
| 2026-01 | 112 | 28,21% | 285 | 196.461 |
| 2026-02 | 117 | 29,47% | 280 | 198.956 |
| 2026-03 | 93 | 23,43% | 304 | 204.836 |
| 2026-04 | 100 | 25,19% | 297 | 199.800 |
| 2026-05 | 90 | 22,67% | 307 | 205.065 |
| 2026-06 | 84 | 21,16% | 313 | 211.235 |
| 2026-07 | 91 | 22,92% | 306 | 209.335 |
| 2026-08 | 98 | 24,69% | 299 | 87.822 |

Fevereiro/2024 apresenta a maior proporção de ausências (122; 30,73%), seguido de março/2024 (119; 29,97%) e janeiro/2024 (118; 29,72%). Outubro/2023 e junho/2026 têm a menor proporção, ambos com 84 ausências (21,16%). Nenhum mês tem todos os valores disponíveis.

**Municípios com maior incompletude — confirmado**

Denominador: 36 meses. Nomes reproduzem a grafia da fonte. A tabela mostra os primeiros 18 municípios; o próximo grupo tem 30 ausências e está detalhado, com todos os 397 municípios, no manifesto. Ordenação por ausências decrescentes e código crescente, sem desempate por produção.

| IBGE6 | Município | Ausências | Proporção |
| --- | --- | ---: | ---: |
| 410780 | FLORAI | 35 | 97,22% |
| 410870 | GRANDES RIOS | 35 | 97,22% |
| 411640 | NOSSA SENHORA DAS GRACAS | 34 | 94,44% |
| 410337 | BRASILANDIA DO SUL | 33 | 91,67% |
| 411360 | LOBATO | 33 | 91,67% |
| 411490 | MARILANDIA DO SUL | 33 | 91,67% |
| 412580 | SAO PEDRO DO IVAI | 33 | 91,67% |
| 412830 | UNIFLOR | 33 | 91,67% |
| 410832 | FRANCISCO ALVES | 32 | 88,89% |
| 411065 | IRACEMA DO OESTE | 32 | 88,89% |
| 411342 | LIDIANOPOLIS | 32 | 88,89% |
| 411810 | PARANACITY | 32 | 88,89% |
| 411260 | JARDIM OLINDA | 31 | 86,11% |
| 411375 | LUNARDELLI | 31 | 86,11% |
| 411660 | NOVA AMERICA DA COLINA | 31 | 86,11% |
| 411729 | NOVO ITACOLOMI | 31 | 86,11% |
| 412862 | ALTO PARAISO | 31 | 86,11% |
| 412880 | XAMBRE | 31 | 86,11% |

Flórida (`410810`) e Rio Bom (`412210`) não têm linhas no CSV. Essa ausência de municípios é distinta dos 3.634 campos vazios nas linhas existentes. O motivo permanece sem resolução; nenhum registro foi acrescentado para esses territórios. Incompletude documental não permite classificar a assistência local.

**Mudanças temporais e agosto/2026 — confirmado e limites**

Uma comparação individual requer o mesmo código, o mês imediatamente anterior e os dois valores observados. Não se busca o último valor disponível atravessando lacunas. Quantidades com base zero permitem diferença absoluta, mas deixam o percentual indefinido, inclusive em `0 → 0`. O limiar de 50% é uma convenção descritiva explícita para revisão, sem calibração clínica ou teste de significância. Não equivale à detecção de erro.

Na fonte inteira, há 1.913 sinalizações de aumento ≥ 50%, 1.449 de queda ≥ 50%, 5.924 pares abaixo desse limiar e 5.006 linhas sem percentual avaliável. A primeira competência de cada município integra esse último grupo por não ter anterior na fonte. O manifesto contém 35 comparações mensais sobre grupos comuns observados. A composição desses grupos pode mudar entre comparações; eles não constituem um painel balanceado único para toda a série.

Em julho/2026, 306 municípios têm quantidade disponível, com soma 209.335; em agosto, são 299, soma 87.822. A redução de 58,05% dessas somas é descritiva e mistura grupos diferentes. Comparando apenas os **260 municípios observados nos dois meses**, as somas são 205.741 e 87.498: redução de 57,47%. Há 46 municípios observados somente em julho e 39 somente em agosto. No grupo comum, 79 apresentam redução de pelo menos 50% (limiar inclusivo).

Agosto tem 98 ausências (24,69%), frente a 91 em julho (22,92%); essa variação de cobertura não explica, por si, toda a redução no grupo comum. O resultado não identifica a causa. Meses adjacentes observados tornam o cálculo definido, mas não comprovam equivalência dos processos administrativos, completude da publicação ou comparabilidade assistencial.

**Hipóteses a verificar externamente:** revisões da produção, diferenças no processamento ou no estágio de divulgação podem contribuir para mudanças. Nenhuma dessas hipóteses foi confirmada por esta camada. Agosto/2026 permanece na base derivada e recebe a marca de adequação à modelagem pendente de verificação, sem ser declarado mês incompleto.

**Critérios do experimento principal — reprodução sem treinamento**

Os critérios foram lidos no código existente dos notebooks, sem executar células, e reproduzidos em Python independente sobre a fonte validada:

1. Restringir o calendário a setembro/2023–julho/2026, 35 meses. Agosto é mantido no derivado, mas não pertence ao recorte do experimento original.
2. Considerar janela de seis meses consecutivos: três entradas e três alvos, todos observados. Zero observado é válido; campo vazio invalida a janela.
3. Reservar fevereiro, março e abril/2026 como entrada do teste e maio, junho e julho/2026 como alvos.
4. Contar janelas históricas cujo último alvo termine até abril/2026 e exigir pelo menos oito, além da janela de teste completa.

| Etapa | Municípios |
| --- | ---: |
| Presentes na fonte | 397 |
| Três alvos de maio–julho disponíveis | 252 |
| Seis meses de fevereiro–julho disponíveis | 215 |
| Teste completo e pelo menos oito janelas históricas | 197 |
| Teste completo, mas menos de oito janelas históricas | 18 |

Os 197 municípios representam 49,62% dos 397 e somam 4.622 janelas históricas pelos critérios de seleção. Essa quantidade não corresponde necessariamente às janelas de ajuste efetivo após a divisão de validação temporal da LSTM. Janelas sobrepostas compartilham observações; separação cronológica não estabelece independência estatística entre observações ou municípios.

A lista ordenada dos 197 códigos consta do manifesto; SHA-256 da concatenação ASCII dos códigos separados por vírgula:

```text
c7589dab3bc896459a3b25cf41b2fd0852dd26321a3f84b7db441061214fcc29
```

Essa reprodução confere a seleção descrita sobre o CSV identificado. Não reexecuta nem valida métricas, pesos, predições ou resultados de treinamento. O subconjunto pode favorecer registros mais contínuos e não demonstra representatividade dos demais municípios.

**Oracle — diferenças conhecidas e ainda não conciliadas**

Os números seguintes vêm da auditoria somente leitura anterior desta sessão, em 14/11/2026. Foram preservados como contexto histórico; **nenhuma conexão nem consulta Oracle foi executada pela implementação ou pelos testes desta camada**.

| Comparação anterior | Resultado registrado |
| --- | --- |
| Oracle | 14.364 linhas, 399 municípios, 36 meses, 3.910 zeros numéricos, nenhum NULL na quantidade |
| CSV | 14.292 linhas, 397 municípios, 36 meses, 3.634 campos vazios, nenhum zero numérico |
| Chaves comuns | 14.292 |
| Zero Oracle / campo vazio CSV | 3.634 |
| Zero Oracle / positivo CSV | 204 |
| Não zero Oracle / positivo CSV | 10.454; essa classificação não afirma igualdade das quantidades |
| Apenas Oracle | 72 linhas: Flórida e Rio Bom, 36 meses cada, com zero |

Assim, 3.910 = 3.634 + 204 + 72; substituir globalmente os zeros do Oracle por ausências seria injustificado. Na auditoria anterior, uma versão histórica da ingestão continha preenchimento artificial de grade com zero e alternativas de campos de origem. A existência desse mecanismo não prova a origem de cada divergência atual. O código atual, inspecionado naquela auditoria, distingue planejamento de ausências e validação de quantidades, mas isso não reclassifica retrospectivamente os registros persistidos.

O código atual de ingestão local usa `PA_CMP` como competência e `PA_MUNPCN` como campo municipal; o painel CSV declara mês de processamento. A equivalência entre `PA_CMP` e o processamento do extrator não foi demonstrada. Deve-se conferir o dicionário SIA aplicável, os instrumentos de registro, a referência territorial efetiva e os filtros de aprovação antes de conciliar. A atribuição territorial declarada de residência não assegura que todos os instrumentos identifiquem individualmente a residência do paciente.

As descrições genéricas de fonte existentes no Oracle não documentam, por registro, o arquivo original, seu hash e todos os campos e filtros. A conciliação exige essas evidências e comparação de quantidades em chaves e definições equivalentes. A nova camada não soluciona essas divergências, não substitui a fonte CSV e não escreve no banco.

**CNES/IBGE e limites de interpretação**

O código local de IBGE consulta população no último período disponível e proporção de pessoas com 60 anos ou mais no Censo 2022 (`src/ingestao/http_ibge.py`). A proporção é armazenada em escala 0–1. Uma população de outro ano não pode ser combinada com essa proporção como se fosse uma contagem de idosos observada na mesma data. Não foram feitas novas consultas IBGE nesta execução.

O código de CNES (`src/ingestao/datasus_pr.py`) conta identificadores profissionais únicos da família CBO `2236` por município na competência selecionada. Essa contagem não equivale a estabelecimentos, horas contratadas, capacidade de atendimento ou profissionais equivalentes em tempo integral; o trecho não estabelece um recorte exclusivo de vínculos SUS. Profissionais e estabelecimentos estão territorializados pela oferta, enquanto a produção CSV tem residência como recorte declarado. Deslocamentos entre municípios também precisam ser considerados. Não foram feitos downloads ou processamento CNES.

Taxas futuras devem registrar ano da população, competência CNES, definição territorial, cobertura SUS, carga horária e disponibilidade efetiva de serviços. Produção aprovada não é contagem de pessoas nem mede diretamente necessidade clínica, demanda reprimida ou insuficiência. Comparações de oferta e população exigem harmonização de códigos de seis/sete dígitos com cadastro validado, sem supor que simples alteração do formato concilie os conceitos.

**Uso recomendado na futura EDA e pendências**

A camada resolve a falta de indicadores explícitos, a ambiguidade operacional entre campo vazio e zero e a ausência de uma rotina independente para reproduzir a seleção e rastrear a fonte. A qualidade dos dados e as divergências administrativas permanecem questões abertas.

Na futura revisão da EDA, recomenda-se:

1. Apresentar disponibilidade por mês e território antes dos totais de produção, preservando lacunas nos gráficos.
2. Exibir denominadores e composição dos grupos comparados; distinguir somas disponíveis de somas em grupo comum e não conectar valores atravessando meses ausentes.
3. Manter agosto identificado e separado das conclusões de modelagem até a verificação de sua adequação.
4. Explicar os filtros 397 → 252 → 215 → 197, sua cobertura e possível viés de seleção; discutir os 18 municípios em grupo próprio quando autorizado.
5. Usar datas temporais e códigos com os mesmos critérios da LSTM, sem tratar as janelas como amostras independentes.
6. Documentar as etapas executadas, interpretar sazonalidade e distribuição territorial com as limitações de cobertura e evitar inferências sobre necessidade assistencial a partir de produção isolada.

Dependem de verificação externa ou de autorização futura: origem da ausência de Flórida/Rio Bom; natureza dos campos vazios do TabNet; estágio e revisões de agosto/2026; equivalência entre processamento e atendimento nos diferentes arquivos; conciliação individual Oracle–CSV; harmonização CNES/IBGE e oferta SUS; integração do derivado aos notebooks. Nenhuma dessas operações foi realizada automaticamente.

**Testes executados e preservação do escopo**

Os 14 testes focados passaram. Foram verificados: dimensões e hash da fonte; igualdade das seis colunas originais e ordem de todas as linhas após serialização; códigos, competências, quantidades e ausências; semântica de ausente/zero/positivo; rejeição de inconsistências e duplicatas; lacunas e base zero nas comparações; grupo comum mensal; corte histórico e mínimo de oito janelas; teste incompleto; seleção real; flags de agosto; igualdade byte a byte das duas saídas em diretórios temporários distintos; recusa de sobrescrita; hash divergente sem criação de saída; CLI executada fora da raiz sem escrita no modo de validação.

O CSV original foi relido e permaneceu byte a byte idêntico. Os testes não importam código do Oracle, não acessam rede, não ingerem dados e não treinam modelos. A implementação cria apenas os cinco arquivos descritos. Notebooks EDA/LSTM, modelos, código existente, dashboard, README, requirements e `.gitignore` foram preservados. Não houve commit, push, merge, mudança de branch ou adição ao índice do Git.
