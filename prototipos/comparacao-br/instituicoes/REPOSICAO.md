# O que acontece se todos tiverem de repor o equipamento?

Este controle adicional foi definido depois de observar a redução da capacidade instalada no teste inicial de 3.600 dias. Os parâmetros escolhidos no treino foram preservados. A pergunta é se o atendimento continua vantajoso quando a comunidade exige a mesma conservação dos equipamentos iniciais em todos os arranjos.

A cada 30 dias o equipamento perde 0,2% de capacidade. Repor só essa fração da capacidade inicial de 1,15 exige instalar 0,0023 cesta por dia de capacidade a cada mês. Como a instalação custa 30 dias de trabalho de referência por unidade de capacidade, esse programa mínimo consome **0,23% da dotação de trabalho diária**, mais os insumos correspondentes. A despesa sai dos mesmos recursos disponíveis à produção e à pesquisa, inclusive no último mês. A conta do fornecedor privado registra a folha correspondente.

| Regra | Projeto por linha |
| --- | --- |
| Decisão original | Cada sistema mantém a regra de investimento de partida. Uma linha pode terminar menor do que começou. |
| Piso e expansão | Cada uma das 207 linhas repõe, no mínimo, o desgaste correspondente ao seu tamanho inicial. Projetos maiores continuam permitidos. Evita-se cobrar duas vezes a parte já coberta pelo projeto próprio. Na disputa pelo limite de 2,5% da dotação, a reposição inicial tem prioridade. |
| Capacidade fixa | Cada linha repõe exatamente a depreciação do tamanho inicial. Suprime-se a expansão de todas as linhas. A capacidade física instalada tem de ficar em 1,15 em todos os regimes. |

O piso preserva a base original, sem exigir a manutenção indefinida de cada expansão posterior. Trata-se de uma obrigação adicional inclusive no mercado de compra pública voluntária. Uma firma pode perder dinheiro ao cumpri-la. São controles institucionais hipotéticos. As escolhas de cada lote extra continuam obedecendo à regra do respectivo arranjo.

O ensaio usa os três arranjos do [teste de escolha](AJUSTE.md) e teto de 90% das horas. Nenhuma regra é reotimizada. São 864 execuções de 900 dias com as escolhas já gravadas, oito ambientes e 12 sequências novas de 90301 a 90312. Acrescentam-se 360 execuções de 3.600 dias, em choques combinados e interrupções repetidas, com dez sequências de 90401 a 90410. No horizonte longo repetimos tanto os parâmetros originais quanto os escolhidos. Os números aleatórios são compartilhados dentro de cada comparação. A avaliação considera cobertura, primeiro quinto, falta de mínimos, trabalho por cesta, pesquisa, investimento e capacidade final. Os intervalos pontuais usam as mesmas 4.000 reamostragens por sequência.

Para isolar a mudança de investimento, só os processos de trabalho dedicados a esse controle recebem a implementação alternativa de investimento. A opção original é comparada ao motor sem a extensão nos testes. As tabelas guardam a identificação da regra em cada trajetória. A conservação de capacidade nominal não garante o mesmo estado de manutenção, a mesma localização, a mesma técnica instalada ou o mesmo capital humano fora do modelo.
