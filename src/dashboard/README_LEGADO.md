# Streamlit legado

Esta pasta preserva a implementação auditada no commit `7a890c4` e seus testes
de apresentação. A exclusão recebida da `origin/main` foi conciliada mantendo
essa evidência, sem restabelecer o Streamlit como interface principal.

A interface oficial é FastAPI (`src/api`) com React (`web`). Não há inicialização
deste módulo pela API, pelo React ou pelo comando oficial da aplicação.

`app.py` contém leituras Oracle ao ser executado/importado e não deve ser
carregado em testes locais ou auditorias sem autorização de leitura. Os testes
do Bloco 3A usam o helper puro `apresentacao.py` e apenas o trecho de ranking
extraído por AST, com Streamlit substituído por um stub. A proporção de idosos
permanece 0–1 na origem e só a cópia de apresentação usa 0–100.

Uma remoção futura deve preservar essa rastreabilidade e substituir as regressões
por testes equivalentes da interface oficial antes de retirar os arquivos.
