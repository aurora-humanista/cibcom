# Segundo teste após o resultado das preferências

O [protocolo original](PROTOCOLO.md) fica preservado. As comparações abaixo foram definidas depois da primeira avaliação e antes de calcular as sequências 88501 a 88515. O novo teste é exploratório.

O que motivou a mudança foi uma falha observada no teste de preferências. Com a reserva imediata e a parcela de 10% a 20%, quando o primeiro quinto deu maior peso aos alimentos, houve perdas no primeiro dia nas 16 combinações de cenário e data, apesar da melhora média nos primeiros 60 dias. Também não se pode redistribuir a renda de partida se todos já recebem a mesma parcela.

Nos pilotos com as sequências 87201 e 87202, investigamos combinar a formação gradual do estoque com encomendas mais rápidas, elevar o teto da parcela igual a 25%, 30%, 35% ou 40% e conservar uma pequena oferta de alimentos acima do mínimo. Liberar mercadorias indiscriminadamente podia agravar a falta alimentar. Testamos limites de estoque entre zero e três dias do mínimo. O limite de três dias preservou mais da reserva. A prioridade aos pedidos rápidos pode agravar a falta mais tarde.

## Desenho complementar

Manter 900 dias, teto de 90% das horas, oito cenários, datas de troca 0 e 180. Cruzar cada sequência com os três perfis de preferência do protocolo original, o perfil comum e o perfil comum com dotação inicial igual. Registrar as vendas e o saldo dos cinco grupos em tempo real. Usar os mesmos sorteios, preferências e filas anteriores à troca em cada par. As alternativas conhecem apenas a oferta observada e os prazos técnicos. Nenhuma escolhe seus parâmetros em função do perfil de quem compra.

| Nome nos dados | Formação do estoque e decisão sobre a verba livre |
|---|---|
| `atual` | Cibcom mensal de referência. |
| `protegida` | Reserva imediata e parcela original de `min(0,20, 0,10 + 2g)`, com `g` igual à falta da cesta de referência na abertura. |
| `parcela25` | Mesma reserva e parcela de `min(0,25, 0,10 + 3g)`. |
| `balcao` | Mesma fórmula de `parcela25`. Antes de calcular `g`, se houver mais de três mínimos diários reservados, abrir apenas o necessário acima disso para completar na oferta livre de cada alimento metade da parte adicional de referência. Com mínimo 0,80, a meta de oferta é 0,10 e o limite de retenção abaixo do qual nada sai é 2,40. A compra continua facultativa e paga. |
| `reforco` | Reserva imediata e parcela de `min(0,35, 0,10 + 5g)`. O máximo líquido que muda de destinatário passa de 2,4% para 4,2% da verba livre. |
| `mensal_reforco` | Aplicar a mesma fórmula de `reforco` ao mensal, conservando a regra de formação de estoque deste último. |
| `ritmo` | Usar a parcela original, formar a reserva linearmente em 45 dias e priorizar os prazos curtos apenas na primeira encomenda, com peso `exp(−0,08 × meses de prazo adicionais)` sobre a parte livre. |

As frações acima e a meta de oferta adicional de `balcao` usam o calendário original, com 240 dias de proteção integral e 120 de retirada gradual. Registros de estoque e compras podem afetar os dias posteriores. No perfil de parcelas iguais o primeiro grupo é só uma referência contábil, sem desvantagem de renda.

A comparação de interesse é `reforco` contra `atual` quando o primeiro quinto atribui maior peso aos alimentos. Exigir em cada combinação os mesmos quatro critérios iniciais do protocolo. Mostrar também o resultado dos demais perfis, a incidência nos cinco grupos, a falta dos mínimos, os dias com perda depois da retirada, o custo por cesta e a mudança da produção. Comparar a liberação física com a parcela de 25% isolada, o reforço com a parcela original e o reforço com o mensal sob a mesma fórmula. Manter os mesmos intervalos pareados, sem juntar cenários, datas ou dias como observações independentes. Este bloco não compara os mercados.
